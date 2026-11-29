#pragma once

#include <cymcp/core.hpp>
#include <cymcp/http.hpp>
#include <filesystem>
#include <string_view>

class TaskService;

namespace mcp_access {
struct Option {
    cymcp::LocalAccessProfile profile;
    std::string_view id;
    const char* label;
};

inline constexpr Option options[] {
    {cymcp::LocalAccessProfile::free, "free", "Free"},
    {cymcp::LocalAccessProfile::local_controlled, "local_controlled", "Local contrôlé"},
    {cymcp::LocalAccessProfile::token_only, "token_only", "Jeton seul"},
    {cymcp::LocalAccessProfile::protected_access, "protected", "Protégé"},
};

// Used when nothing was chosen (no file, or a file without a profile).
// Free: loopback MCP without a token or additional operation permissions.
inline constexpr cymcp::LocalAccessProfile defaultProfile = cymcp::LocalAccessProfile::free;

const Option& option(cymcp::LocalAccessProfile profile);
cymcp::LocalAccessProfile parse(std::string_view id);
cymcp::LocalAccessProfile fromConfig(const cymcp::Json& config);
std::filesystem::path configPath();
cymcp::LocalAccessProfile load(const std::filesystem::path& path);
void save(const std::filesystem::path& path, cymcp::LocalAccessProfile profile);
// /v1 keeps authentication and controlled operations; /mcp follows the profile.
std::unique_ptr<cymcp::LocalHttpServer> makeHttpServer(
    TaskService& tasks, cymcp::LocalAccessProfile profile, std::string sdkToken = {});
}
