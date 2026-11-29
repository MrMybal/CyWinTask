#pragma once
#include <cymcp/core.hpp>
#include <windows.h>
#include <filesystem>
#include <fstream>
#include <stdexcept>

// Installed copies retain their historical paths. Portable copies never inherit
// another installation's AppData or registry settings implicitly.
namespace app_paths {
inline constexpr const char* appId = "mrmybal.cywintask";
inline std::filesystem::path root() {
    std::wstring value(32768, L'\0');
    const auto count = GetModuleFileNameW(nullptr, value.data(), static_cast<DWORD>(value.size()));
    if (!count || count >= value.size()) throw std::runtime_error("Application path unavailable");
    value.resize(count);
    return std::filesystem::path(value).parent_path();
}
inline cymcp::Json jsonFile(const std::filesystem::path& file) {
    std::ifstream input(file);
    return cymcp::Json::parse(input);
}
inline bool portable(const std::filesystem::path& folder = root()) {
    return std::filesystem::exists(folder / L"_cyinstall/portable.json");
}
inline std::filesystem::path localPath(const std::filesystem::path& folder, const std::string& name) {
    const auto relative = std::filesystem::u8path(name);
    if (relative.empty() || relative.is_absolute() || relative.has_root_name())
        throw std::runtime_error("Invalid portable data path");
    auto candidate = folder;
    for (const auto& part : relative) {
        if (part == L".." || part == L".") throw std::runtime_error("Portable path traversal refused");
        candidate /= part;
        const auto attributes = GetFileAttributesW(candidate.c_str());
        if (attributes != INVALID_FILE_ATTRIBUTES && (attributes & FILE_ATTRIBUTE_REPARSE_POINT))
            throw std::runtime_error("Portable data links are not permitted");
    }
    return candidate;
}
inline cymcp::Json portableReceipt(const std::filesystem::path& folder) {
    const auto marker = jsonFile(folder / L"_cyinstall/portable.json");
    const auto receipt = jsonFile(folder / L"_cyinstall/app-install.json");
    if (marker.value("portable_format", 0) != 1 || marker.value("app_id", "") != appId
        || receipt.value("app_id", "") != appId || !receipt.value("portable", false)
        || receipt.value("install_dir", "") != "." || receipt.value("scope", "user") != "user")
        throw std::runtime_error("Invalid CyWinTask portable receipt");
    return receipt;
}
inline std::filesystem::path directory(const char* kind, const std::filesystem::path& folder = root()) {
    if (portable(folder)) {
        const auto receipt = portableReceipt(folder);
        return localPath(folder, receipt.at("paths").at(kind).get<std::string>());
    }
    wchar_t value[32768] {};
    const auto count = GetEnvironmentVariableW(L"LOCALAPPDATA", value, 32768);
    if (!count || count >= 32768) throw std::runtime_error("LOCALAPPDATA unavailable");
    auto result = std::filesystem::path(value) / L"CyWinTask";
    if (std::string_view(kind) == "data") result /= L"chat";
    else if (std::string_view(kind) != "config") result /= kind;
    return result;
}
inline cymcp::Json uiSettings() {
    try { return jsonFile(directory("config") / L"ui.json"); }
    catch (...) { return cymcp::Json::object(); }
}
inline void saveUiSetting(const char* name, int value) {
    try {
        auto data = uiSettings();
        if (!data.is_object()) data = cymcp::Json::object();
        data[name] = value;
        const auto folder = directory("config");
        std::filesystem::create_directories(folder);
        const auto temp = folder / L"ui.json.tmp";
        { std::ofstream output(temp, std::ios::binary | std::ios::trunc); output << data.dump(2); if (!output) return; }
        MoveFileExW(temp.c_str(), (folder / L"ui.json").c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH);
    } catch (...) { /* Like registry settings, a read-only folder must not stop the UI. */ }
}
}
