#pragma once
#include <cymcp/resources.hpp>

// Portable host integration: no UI, shell, JavaScript process or filesystem search.
// The host selects document files explicitly; their bodies are loaded on first read.
class ToolIntegration {
public:
    ToolIntegration(std::shared_ptr<const cymcp::Registry>, const cymcp::Json& configuration,
                    const std::filesystem::path& applicationRoot);
    static cymcp::Json configuration();
    std::shared_ptr<const cymcp::Registry> tools() const { return tools_; }
    std::shared_ptr<cymcp::ResourceRegistry> resources() const { return resources_; }
private:
    std::shared_ptr<cymcp::ResourceRegistry> resources_;
    std::shared_ptr<const cymcp::Registry> tools_;
};
