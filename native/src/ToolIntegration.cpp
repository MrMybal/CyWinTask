#include "ToolIntegration.h"
#include <cymcp/insight.hpp>
#ifdef CYMCP_HAS_CODE_MODE
#include <cymcp/code_mode.hpp>
#endif
#include <cstdlib>
#include <fstream>
#include <mutex>

using namespace cymcp;
namespace {
std::string fileUri(const std::filesystem::path& file) {
    const auto utf8 = std::filesystem::absolute(file).generic_u8string();
    std::string uri = "file://";
    if (utf8.empty() || utf8.front() != '/') uri += '/';
    constexpr char hex[] = "0123456789ABCDEF";
    for (unsigned char c : utf8) {
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')
            || c == '/' || c == ':' || c == '-' || c == '_' || c == '.' || c == '~') uri += c;
        else { uri += '%'; uri += hex[c >> 4]; uri += hex[c & 15]; }
    }
    return uri;
}
Json defaultDocumentation(const std::filesystem::path& root) {
    return Json::array({
        {{"id", "ai-guide"}, {"title", "CyWinTask agent guide"}, {"kind", "ai"},
         {"uri", "cywintask://documentation/ai"}, {"format", "markdown"},
         {"mime_type", "text/markdown"}, {"path", "Documentation/DocAI.md"}},
        {{"id", "manual"}, {"title", "CyWinTask complete manual / Manuel complet"},
         {"uri", fileUri(root / "Documentation/Documentation.html")},
         {"format", "cydoc"}, {"mime_type", "text/html"}},
        {{"id", "manual-en"}, {"title", "CyWinTask manual: readable English text"},
         {"uri", "cywintask://documentation/manual/en"}, {"format", "markdown"},
         {"mime_type", "text/markdown"}, {"language", "en"}, {"path", "Documentation/DocData/manual-en.md"}},
        {{"id", "manual-fr"}, {"title", "Manuel CyWinTask : texte français lisible"},
         {"uri", "cywintask://documentation/manual/fr"}, {"format", "markdown"},
         {"mime_type", "text/markdown"}, {"language", "fr"}, {"path", "Documentation/DocData/manual-fr.md"}}
    });
}
void addDocument(ResourceRegistry& registry, const DocumentationLink& link,
                 const std::filesystem::path& path, bool binary) {
    // Stat metadata only. Missing optional exports remain discoverable as unreadable links.
    std::error_code error;
    const auto size = std::filesystem::file_size(path, error);
    if (error) return;
    constexpr std::size_t maxDocumentBytes = 16 * 1024 * 1024;
    if (size > maxDocumentBytes) throw Error("InvalidOptions", "Documentation file exceeds 16 MiB");
    struct Snapshot { std::mutex mutex; std::shared_ptr<const std::string> bytes; };
    auto snapshot = std::make_shared<Snapshot>();
    Resource resource;
    resource.uri = link.uri;
    resource.name = link.title;
    resource.description = link.description;
    resource.mime_type = link.mime_type.empty() ? "text/plain" : link.mime_type;
    resource.size = static_cast<std::size_t>(size);
    resource.binary = binary;
    resource.read = [path, size, snapshot](std::size_t offset, std::size_t length, const CallContext& context) {
        context.cancellation.check();
        std::lock_guard lock(snapshot->mutex);
        if (!snapshot->bytes) {
            std::ifstream input(path, std::ios::binary);
            if (!input) throw Error("Unavailable", "Documentation file cannot be opened");
            std::string bytes(static_cast<std::size_t>(size), '\0');
            input.read(bytes.data(), static_cast<std::streamsize>(bytes.size()));
            if (input.gcount() != static_cast<std::streamsize>(size) || input.peek() != EOF)
                throw Error("Unavailable", "Documentation changed; restart to refresh its snapshot");
            context.cancellation.check();
            snapshot->bytes = std::make_shared<const std::string>(std::move(bytes));
        }
        return offset < snapshot->bytes->size() ? snapshot->bytes->substr(offset, length) : std::string();
    };
    registry.add(std::move(resource));
}
}

Json ToolIntegration::configuration() {
    Json defaults = {{"documentation", {{"enabled", true}}}};
#ifdef CYMCP_HAS_CODE_MODE
    defaults["code_mode"] = true;
#else
    defaults["code_mode"] = false;
#endif
    const char* configured = std::getenv("CYWINTASK_TOOLS_CONFIG");
    if (!configured || !*configured) return defaults;
    std::ifstream input(std::filesystem::u8path(configured), std::ios::binary);
    if (!input) throw Error("InvalidOptions", "Cannot read CYWINTASK_TOOLS_CONFIG");
    try {
        const auto overrides = Json::parse(input);
        if (!overrides.is_object()) throw Error("InvalidOptions", "Tool configuration must be an object");
        defaults.merge_patch(overrides);
        return defaults;
    }
    catch (const Error&) { throw; }
    catch (...) { throw Error("InvalidOptions", "Invalid tool configuration JSON"); }
}

ToolIntegration::ToolIntegration(std::shared_ptr<const Registry> registry, const Json& config,
                               const std::filesystem::path& root) {
    CYMCP_INSIGHT_SCOPE("CyWinTask/Tools/Configure");
    if (!config.is_object()) throw Error("InvalidOptions", "Tool configuration must be an object");
    const bool codeMode = config.value("code_mode", false);
#ifndef CYMCP_HAS_CODE_MODE
    if (codeMode) throw Error("Unsupported", "Rebuild with CYMCP_BUILD_CODE_MODE=ON to enable Code Mode");
#endif
    // Separate stores per controlled/unrestricted host integration; the SDK additionally
    // binds every retained result and cursor to the calling principal and its TTL.
    resources_ = std::make_shared<ResourceRegistry>(Policy::allow_all());
    ToolGatewayOptions options;
    struct Document { DocumentationLink link; std::filesystem::path path; bool binary; };
    std::vector<Document> documents;
    if (config.contains("documentation")) {
        const auto& documentation = config.at("documentation");
        if (!documentation.is_object()) throw Error("InvalidOptions", "documentation must be an object");
        if (documentation.value("enabled", false)) {
            const auto entries = documentation.value("entries", defaultDocumentation(root));
            if (!entries.is_array() || entries.empty()) throw Error("InvalidOptions", "Documentation requires entries");
            for (const auto& entry : entries) {
                DocumentationLink link;
                link.id = entry.at("id").get<std::string>();
                link.title = entry.at("title").get<std::string>();
                link.uri = entry.at("uri").get<std::string>();
                link.kind = entry.value("kind", "app");
                link.format = entry.value("format", "link");
                link.mime_type = entry.value("mime_type", "");
                link.description = entry.value("description", "");
                link.language = entry.value("language", "");
                link.version = entry.value("version", "");
                options.documentation.push_back(link);
                if (entry.contains("path"))
                    documents.push_back({link, root / std::filesystem::u8path(entry.at("path").get<std::string>()),
                        entry.value("binary", link.format == "pdf")});
            }
        }
    }
    // Gateway validates all link metadata before registering host-selected files.
#ifdef CYMCP_HAS_CODE_MODE
    if (codeMode) {
        CodeModeOptions code;
        code.gateway = options;
        // One worker per execution: collector/UI handlers retain their existing contract.
        CodeModeGateway gateway(std::move(registry), code, resources_);
        tools_ = gateway.tools();
    } else
#endif
    {
        ToolGateway gateway(std::move(registry), options, resources_);
        tools_ = gateway.tools();
    }
    for (const auto& document : documents) addDocument(*resources_, document.link, document.path, document.binary);
}
