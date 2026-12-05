#include "ToolIntegration.h"
#include "AppTraceSession.h"
#include <atomic>
#include <cstdlib>
#include <fstream>
#include <future>
#include <iostream>

using namespace cymcp;
namespace {
void require(bool value, const char* message) {
    if (!value) throw std::runtime_error(message);
}
template<class F> void rejected(F&& call) {
    try { call(); } catch (const Error&) { return; }
    throw std::runtime_error("Expected a rejected call");
}
struct TempDirectory {
    std::filesystem::path path = std::filesystem::temp_directory_path() / ("cywintask-gateway-" + random_token());
    TempDirectory() { std::filesystem::create_directories(path); }
    ~TempDirectory() { std::error_code error; std::filesystem::remove_all(path, error); }
};
void check(bool codeMode) {
    TempDirectory directory;
    const auto document = directory.path / "guide.md";
    { std::ofstream out(document); out << "OLD guide\n"; }
    std::atomic_int calls{0};
    std::atomic_bool allowed{true};
    auto registry = std::make_shared<Registry>(Policy([&](const CallContext&, const std::string&, const Json&) {
        return allowed ? Decision::allow : Decision::deny;
    }));
    registry->add({"system.summary", "Read a private test measurement with a complete useful description.",
        {{"type", "object"}, {"additionalProperties", false}}, {{"type", "object"}}, true,
        [&](const Json&, const CallContext& context) { context.cancellation.check(); ++calls; return Json{{"count", 7}}; }});
    registry->add({"process.get", "Inspect the selected process by PID.",
        {{"type", "object"}, {"properties", {{"pid", {{"type", "integer"}, {"minimum", 1}}}}},
         {"required", {"pid"}}, {"additionalProperties", false}}, {{"type", "object"}}, true,
        [&](const Json& args, const CallContext& context) { context.cancellation.check(); ++calls;
            return Json{{"pid", args.at("pid")}, {"name", "fixture"}}; }});
    registry->add({"process.report", "Read report lines for diagnostics; native grep keeps useful context.",
        {{"type", "object"}, {"additionalProperties", false}}, Json::object(), true,
        [&](const Json&, const CallContext& context) { context.cancellation.check(); ++calls;
            return Json("before\nERROR one\nafter\nERROR two\ntail\nERROR three\nend\n"); }});
    Json config = {{"code_mode", codeMode}, {"documentation", {{"enabled", true}, {"entries", Json::array({
        {{"id", "ai"}, {"title", "Agent guide"}, {"uri", "cywintask://test/guide"},
         {"kind", "ai"}, {"format", "markdown"}, {"path", "guide.md"}},
        {{"id", "manual"}, {"title", "Full CyDoc"}, {"uri", "https://example.invalid/manual"}, {"format", "cydoc"}},
        {{"id", "pdf"}, {"title", "PDF reference"}, {"uri", "cywintask://test/pdf"}, {"format", "pdf"},
         {"mime_type", "application/pdf"}, {"path", "guide.md"}},
        {{"id", "api"}, {"title", "API reference"}, {"uri", "https://example.invalid/openapi.json"}, {"format", "openapi"}},
        {{"id", "custom"}, {"title", "Custom format"}, {"uri", "help+custom://manual/start"}, {"format", "custom"}}
    })}}}};
    ToolIntegration integration(registry, config, directory.path);
    const auto tools = integration.tools();
    CallContext context; context.principal = "owner";
    const auto invoke = [&](const std::string& name, const Json& args) { return tools->invoke(name, args, context); };
    const auto bootstrap = tools->describe().dump();
    require(tools->describe().size() == (codeMode ? 6 : 5), "Only discovery bootstrap tools exposed");
    require(bootstrap.find("example.invalid") == std::string::npos, "No documentation links in bootstrap");
    auto groups = invoke("cy_tools_search", {{"view", "categories"}});
    require(groups.at("total_categories") == 2 && groups.at("total_functions") == 3, "Category totals");
    auto selected = invoke("cy_tools_search", {{"category", "process"}, {"query", "diagnostics"}});
    require(selected.at("tools").size() == 1 && selected.at("tools")[0].at("name") == "process.report", "Category and description search");
    auto schema = invoke("cy_tools_describe", {{"name", "process.get"}});
    require(schema.dump().find("required") != std::string::npos, "Original schema discoverable");
    auto single = invoke("cy_tools_call", {{"name", "system.summary"}, {"arguments", Json::object()}});
    require(single.at("count") == 7, "Simple API call");
    const int beforeInvalid = calls;
    rejected([&] { invoke("cy_tools_call", {{"name", "process.get"}, {"arguments", {{"pid", -1}}}}); });
    rejected([&] { invoke("cy_tools_call", {{"name", "process.report"}, {"grep", {{"text", "ERROR"}, {"limit", 0}}}}); });
    allowed = false;
    rejected([&] { invoke("cy_tools_call", {{"name", "system.summary"}}); });
    allowed = true;
    require(calls == beforeInvalid, "Schemas, permissions and grep validated before handler");

    const Json grep = {{"text", "error"}, {"ignore_case", true}, {"limit", 1}, {"context_lines", 1}};
    auto page = invoke("cy_tools_call", {{"name", "process.report"}, {"grep", grep}});
    const int afterReport = calls;
    require(page.at("matches").size() == 1 && !page.at("matches")[0].at("before").empty()
        && !page.at("matches")[0].at("after").empty(), "Native grep with context");
    const auto uri = page.at("resource").at("uri").get<std::string>();
    std::size_t matches = page.at("matches").size();
    while (!page.at("complete").get<bool>()) {
        auto continuation = grep;
        continuation["uri"] = uri;
        continuation["cursor"] = page.at("nextCursor");
        page = invoke("cy_resources_grep", continuation);
        matches += page.at("matches").size();
    }
    require(matches == 3 && calls == afterReport, "Pagination never reexecutes the command");
    CallContext other; other.principal = "another-owner";
    rejected([&] { tools->invoke("cy_resources_read", {{"uri", uri}}, other); });
    require(!invoke("cy_resources_read", {{"uri", uri}}).empty(), "Owner reads retained result");

    const auto links = invoke("cy_tools_search", {{"view", "documentation"}, {"kind", "ai"}});
    require(links.at("total_documents") == 1 && links.at("documentation")[0].at("readable") == true, "Explicit readable AI resource");
    require(calls == afterReport, "Discovery and docs execute no application operation");
    { std::ofstream out(document); out << "NEW guide\n"; }
    require(invoke("cy_resources_read", {{"uri", "cywintask://test/guide"}}).dump().find("NEW guide") != std::string::npos,
        "Document body loaded only on demand");
    auto external = invoke("cy_tools_search", {{"view", "documentation"}, {"query", "CyDoc"}});
    require(external.at("documentation")[0].at("readable") == false, "Index does not download links");
    require(invoke("cy_tools_search", {{"view", "documentation"}}).at("total_documents") == 5, "All configured formats indexed");
    require(invoke("cy_resources_read", {{"uri", "cywintask://test/pdf"}}).at("contents")[0].contains("blob"),
        "Registered PDF resources use binary base64 transport");

    if (codeMode) {
        auto chain = invoke("cy_tools_execute", {{"code",
            "const s = await tools.call('system.summary', {});"
            "const p = await tools.call('process.get', {pid:s.count}); return p.name;"}});
        require(chain.at("result") == "fixture" && chain.at("calls") == 2, "Chained APIs return only useful output");
        auto filtered = invoke("cy_tools_execute", {{"code",
            "const p = await tools.call('process.report', {}, {grep:{text:'ERROR',limit:1,context_lines:1}});"
            "const q = resources.grep({uri:p.resource.uri,text:'ERROR',limit:1,context_lines:1,cursor:p.nextCursor});"
            "return q.matches.length;"}});
        require(filtered.at("result") == 1 && filtered.at("calls") == 1, "Grep before VM and retained continuation");
        auto isolated = invoke("cy_tools_execute", {{"code", "return [typeof process,typeof require,typeof fetch];"}});
        require(isolated.at("result") == Json::array({"undefined", "undefined", "undefined"}), "No Node, shell or network API");
        allowed = false;
        rejected([&] { invoke("cy_tools_execute", {{"code", "return await tools.call('system.summary',{});"}}); });
        allowed = true;
        std::vector<std::future<Json>> parallel;
        for (int i = 0; i < 8; ++i) parallel.push_back(std::async(std::launch::async, [&] {
            return invoke("cy_tools_execute", {{"code", "return (await tools.call('system.summary',{})).count;"}});
        }));
        for (auto& result : parallel) require(result.get().at("result") == 7, "Concurrent independent VMs");
    }
    CallContext cancelled; cancelled.principal = "owner"; cancelled.cancellation.cancel();
    rejected([&] { tools->invoke(codeMode ? "cy_tools_execute" : "cy_tools_call", codeMode
        ? Json{{"code", "return await tools.call('system.summary',{});"}}
        : Json{{"name", "system.summary"}}, cancelled); });
    ToolIntegration plain(registry, Json::object(), directory.path);
    require(plain.tools()->describe().size() == 5 && plain.resources()->list().at("resources").empty(), "Explicit empty integration configuration keeps optional facilities disabled");
    std::cout << "PASS gateway " << (codeMode ? "Code Mode" : "discovery only")
              << ": categories, schemas, calls, grep pages, docs, policies, ownership, cancellation\n";
}
}
int main() {
    AppTraceSession trace;
    CYMCP_INSIGHT_SCOPE("CyWinTask/GatewayChecks");
    try {
        if (!std::getenv("CYWINTASK_TOOLS_CONFIG")) {
            const auto defaults = ToolIntegration::configuration();
            require(defaults.at("documentation").at("enabled") == true, "Host documentation index enabled by default");
#ifdef CYMCP_HAS_CODE_MODE
            require(defaults.at("code_mode") == true, "Host Code Mode enabled by default when compiled");
#else
            require(defaults.at("code_mode") == false, "Host falls back without the Code Mode module");
#endif
        }
        check(false);
#ifdef CYMCP_HAS_CODE_MODE
        check(true);
#else
        rejected([] { ToolIntegration unsupported(std::make_shared<Registry>(), {{"code_mode", true}}, {}); });
#endif
        return 0;
    } catch (const std::exception& error) { std::cerr << "FAIL " << error.what() << '\n'; return 1; }
}
