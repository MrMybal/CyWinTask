#include "../src/UpdateService.h"
#include "../src/AppPaths.h"
#include <windows.h>
#include <shellapi.h>
#include <iostream>

void require(bool condition, const char* label) {
    if (!condition) throw std::runtime_error(label);
    std::cout << "PASS " << label << '\n';
}
int main(int argc, char** argv) {
    if (argc > 1 && std::string(argv[1]) == "--json") {
        std::cout << "{\"type\":\"result\",\"code\":0,\"status\":\"ok\"}\n";
        return 0;
    }
    try {
        using namespace app_update;
        for (const auto code : {0, 100, 102, 103}) {
            const auto output = std::string("{\"type\":\"log\",\"message\":\"a result in a string\"}\n")
                + cymcp::Json{{"type", "result"}, {"code", code}}.dump() + "\n";
            require(parseResult(code, output).ok(), "recognized engine result code");
        }
        require(!parseResult(0, "{\"type\":\"log\"}\n").ok(), "missing final result is an error");
        require(!parseResult(0, "{\"type\":\"result\",\"code\":100}").ok(), "exit code mismatch is an error");
        require(!parseResult(0, "{\"type\":\"result\",\"code\":\"0\"}").ok(), "invalid result types are rejected");
        require(parseResult(5, "{\"type\":\"result\",\"code\":5,\"message\":\"offline\"}").error == "offline",
            "offline error is retained");
        require(parseResult(100, "{\"type\":\"result\",\"code\":0}\n{ \"type\": \"result\", \"code\": 100 }").ok(),
            "last final result wins regardless of JSON spacing");
        const std::vector<std::wstring> arguments {L"", L"a b", L"embedded\"quote", L"C:\\a b\\", L"é日本"};
        const auto line = commandLine(L"C:\\Program Files\\CyWinTask\\_cyinstall\\cyinstall.exe", arguments);
        int count {};
        auto** parsed = CommandLineToArgvW(line.c_str(), &count);
        require(parsed && count == arguments.size() + 1, "Windows argument count survives quoting");
        for (int i = 1; i < count; ++i) require(parsed[i] == arguments[i - 1], "Windows argument survives quoting");
        LocalFree(parsed);
        Service development(false, installationRoot() / "absent-installation");
        development.start(); development.poll(true);
        require(!development.managed() && !development.busy(), "development copy never checks automatically");
        require(!development.openWindow() && !development.result().error.empty(), "unmanaged copy requests setup");
        require(!run(installationRoot() / "absent-installation", {L"check"}).ok(), "missing engine is an explicit error");
        const auto fixture = std::filesystem::temp_directory_path() /
            ("cywintask-updater-pipe-" + std::to_string(GetCurrentProcessId()) + "-" + std::to_string(GetTickCount64()));
        require(!std::filesystem::exists(fixture), "process fixture has a unique temporary directory");
        std::filesystem::create_directories(fixture / "_cyinstall");
        wchar_t executable[32768] {};
        GetModuleFileNameW(nullptr, executable, 32768);
        std::filesystem::copy_file(executable, fixture / "_cyinstall/cyinstall.exe");
        std::filesystem::copy_file(executable, fixture / "_cyinstall/cyinstall-ui.exe");
        const auto writeJson = [](const std::filesystem::path& path, const cymcp::Json& value) {
            std::ofstream file(path); file << value.dump();
        };
        writeJson(fixture / "_cyinstall/cyinstaller.json", {{"app", {{"id", appId}}}});
        writeJson(fixture / "_cyinstall/portable.json", {{"portable_format", 1}, {"app_id", appId}});
        auto locator = cymcp::Json{{"app_id", appId}, {"scope", "user"}, {"portable", true}, {"install_dir", "."},
            {"paths", {{"config", "UserData/config"}, {"data", "UserData/data"}}}};
        writeJson(fixture / "_cyinstall/app-install.json", locator);
        Service portableCopy(false, fixture);
        require(portableCopy.managed(), "relative portable receipt is recognized without system registration");
        require(app_paths::directory("config", fixture) == fixture / "UserData/config", "portable settings resolve from the copy root");
        require(app_paths::directory("data", fixture) == fixture / "UserData/data", "portable history stays local to its copy");
        locator["paths"]["config"] = "../another-copy";
        writeJson(fixture / "_cyinstall/app-install.json", locator);
        bool rejected = false;
        try { app_paths::directory("config", fixture); } catch (...) { rejected = true; }
        require(rejected, "portable data cannot escape to another copy");
        locator["app_id"] = "another.application";
        writeJson(fixture / "_cyinstall/app-install.json", locator);
        require(!Service(false, fixture).managed(), "foreign portable identity is refused");
        bool drained = true;
        for (int i = 0; i < 12; ++i) drained &= run(fixture, {L"startup"}).ok();
        if (std::filesystem::weakly_canonical(fixture).parent_path() ==
                std::filesystem::weakly_canonical(std::filesystem::temp_directory_path()))
            std::filesystem::remove_all(fixture);
        require(drained, "short engine processes retain their final JSON event after exit");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "FAIL " << error.what() << '\n';
        return 1;
    }
}
