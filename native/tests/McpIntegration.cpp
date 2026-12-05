#include "../src/McpAccess.h"
#include "../src/TaskService.h"
#include <algorithm>
#include <iostream>

using namespace cymcp;

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
HttpResponse post(const std::string& url, const Json& body, const std::string& token = {}) {
    HttpRequest request;
    request.url = url;
    request.method = "POST";
    request.body = body.dump();
    request.headers["Content-Type"] = "application/json";
    if (!token.empty()) request.headers["Authorization"] = "Bearer " + token;
    return HttpClient().perform(request);
}
}

int main() {
    try {
        TaskService tasks;
        require(tasks.start(), "collector starts");
        const auto token = random_token();
        for (const auto& option : mcp_access::options) {
            const auto access = local_access_settings(option.profile);
            auto server = mcp_access::makeHttpServer(tasks, option.profile, token);
            const auto base = "http://127.0.0.1:" + std::to_string(server->start());
            HttpRequest request;
            request.url = base + "/.well-known/cymcp";
            const auto advertisement = HttpClient().perform(request);
            require(advertisement.status == 200, "public advertisement requires no credential");
            const auto identity = Json::parse(advertisement.body);
            require(identity == Json{{"protocol", "mcp"}, {"path", "/mcp"}, {"name", "CyWinTask"},
                {"version", version}, {"requiresToken", access.require_token}},
                "advertisement contains only the active identity and authentication requirement");
            require(advertisement.body.find(token) == std::string::npos, "no token in advertisement");
            const auto found = probe_local_mcp(base + "/mcp");
            require(found.name == "CyWinTask" && found.version == version, "SDK probe identifies CyWinTask");
            require(found.status == (access.require_token ? LocalMcpStatus::authentication_required
                : LocalMcpStatus::active), "SDK probe reports the active profile");
            require(!access.require_token || found.advertised, "protected probe uses public advertisement");
            McpClient client(base + "/mcp", access.require_token ? token : "");
            client.connect();
            const auto call = [&](const std::string& name, const Json& args) {
                return client.call_tool("cy_tools_call", {{"name", name}, {"arguments", args}});
            };
            require(client.list_tools().dump().find("cy_tools_call") != std::string::npos, "gateway exposed over MCP");
            const auto categories = client.call_tool("cy_tools_search", {{"view", "categories"}}).at("structuredContent");
            require(categories.at("total_functions") == tasks.registry()->describe().size(), "all operations remain discoverable");
            const auto rights = call("permissions.list", Json::object()).at("structuredContent");
            bool allAllowed = true;
            for (const auto& item : rights.at("items")) allAllowed &= item.at("allowed").get<bool>();
            require(allAllowed == !access.control_operations, "profile retains operation permissions");
            require(call("system.summary", Json::object()).at("structuredContent")
                .contains("process_count"), "real MCP collector call succeeds");
            if (access.require_token) {
                require(post(base + "/mcp", Json::object()).status == 401, "MCP rejects missing token");
                require(post(base + "/mcp", Json::object(), random_token()).status == 401,
                    "MCP rejects incorrect token");
            }
            const Json describe = {{"method", "describe"}};
            require(post(base + "/v1", describe).status == 401, "/v1 remains authenticated");
            require(post(base + "/v1", describe, random_token()).status == 401, "/v1 rejects incorrect token");
            const auto sdk = post(base + "/v1", describe, token);
            require(sdk.status == 200 && Json::parse(sdk.body).at("sdkVersion") == version,
                "SDK describe remains available with a token");
            const auto summary = post(base + "/v1", {{"method", "invoke"}, {"name", "system.summary"}}, token);
            require(summary.status == 200 && Json::parse(summary.body).contains("process_count"),
                "SDK invoke reads real metrics");
            require(post(base + "/v1", {{"method", "invoke"}, {"name", "process.details"},
                {"arguments", {{"pid", 4}, {"created", 1}}}}, token).status == 403,
                "Free MCP does not grant SDK operation permissions");
            require(post(base + "/mcp", describe, access.require_token ? token : "").status == 400,
                "separate MCP handler rejects SDK envelopes");
            std::cout << "PASS " << option.id << ": advertisement, probe, MCP, SDK authentication and real calls\n";
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "FAIL " << error.what() << '\n';
        return 1;
    }
}
