#include "UpdateService.h"
#include "AppPaths.h"
#include <windows.h>
#include <algorithm>
#include <fstream>
#include <sstream>

namespace app_update {
namespace {
std::wstring quote(const std::wstring& value) {
    std::wstring out = L"\"";
    std::size_t slashes = 0;
    for (const auto c : value) {
        if (c == L'\\') { ++slashes; continue; }
        out.append(c == L'"' ? slashes * 2 + 1 : slashes, L'\\');
        slashes = 0;
        out += c;
    }
    out.append(slashes * 2, L'\\');
    return out + L'"';
}
cymcp::Json readJson(const std::filesystem::path& path) {
    std::ifstream input(path);
    return cymcp::Json::parse(input);
}
}
std::filesystem::path installationRoot() {
    std::wstring path(32768, L'\0');
    const auto size = GetModuleFileNameW(nullptr, path.data(), static_cast<DWORD>(path.size()));
    if (!size || size >= path.size()) throw std::runtime_error("Application path unavailable");
    path.resize(size);
    return std::filesystem::path(path).parent_path();
}
std::wstring commandLine(const std::filesystem::path& executable, const std::vector<std::wstring>& args) {
    auto line = quote(executable.wstring());
    for (const auto& arg : args) line += L" " + quote(arg);
    return line;
}
Result parseResult(int code, const std::string& output) {
    Result result;
    result.code = code;
    std::istringstream lines(output);
    std::string line, detail;
    while (std::getline(lines, line)) {
        const auto event = cymcp::Json::parse(line, nullptr, false);
        if (!event.is_object()) continue;
        if (event.value("type", cymcp::Json()) == "result") result.event = event;
        if (event.value("type", cymcp::Json()) == "log" && event.value("level", cymcp::Json()) == "error"
            && event.value("message", cymcp::Json()).is_string()) detail = event.at("message").get<std::string>();
    }
    if (!result.event.is_object() || result.event.value("code", cymcp::Json()) != code)
        result.error = "CyInstaller returned no valid final result (exit " + std::to_string(code) + ")";
    else if (code != 0 && code != 100 && code != 102 && code != 103)
        result.error = result.event.value("message", cymcp::Json()).is_string()
            ? result.event.at("message").get<std::string>()
            : detail.empty() ? "CyInstaller failed (exit " + std::to_string(code) + ")" : detail;
    return result;
}
Result run(const std::filesystem::path& root, const std::vector<std::wstring>& arguments, std::stop_token stop) {
    Result result;
    const auto executable = root / L"_cyinstall/cyinstall.exe";
    SECURITY_ATTRIBUTES security {sizeof(security), nullptr, TRUE};
    HANDLE reader {}, writer {};
    if (!CreatePipe(&reader, &writer, &security, 0)) { result.error = "Cannot create CyInstaller pipe"; return result; }
    SetHandleInformation(reader, HANDLE_FLAG_INHERIT, 0);
    std::vector<std::wstring> args {L"--json"};
    args.insert(args.end(), arguments.begin(), arguments.end());
    auto line = commandLine(executable, args);
    STARTUPINFOW startup {sizeof(startup)};
    startup.dwFlags = STARTF_USESTDHANDLES;
    startup.hStdInput = nullptr;
    startup.hStdOutput = startup.hStdError = writer;
    PROCESS_INFORMATION child {};
    const auto directory = executable.parent_path();
    const bool launched = CreateProcessW(executable.c_str(), line.data(), nullptr, nullptr, TRUE,
        CREATE_NO_WINDOW, nullptr, directory.c_str(), &startup, &child) != FALSE;
    CloseHandle(writer);
    if (!launched) {
        const auto error = GetLastError();
        CloseHandle(reader);
        result.error = "Cannot start installed CyInstaller (Windows " + std::to_string(error) + ")";
        return result;
    }
    CloseHandle(child.hThread);
    std::string output;
    const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(90);
    for (;;) {
        const bool exited = WaitForSingleObject(child.hProcess, 0) == WAIT_OBJECT_0;
        DWORD available {};
        if (PeekNamedPipe(reader, nullptr, 0, nullptr, &available, nullptr) && available) {
            char bytes[4096];
            DWORD count {};
            if (ReadFile(reader, bytes, std::min<DWORD>(available, sizeof(bytes)), &count, nullptr))
                output.append(bytes, count);
        } else if (exited) break;
        else WaitForSingleObject(child.hProcess, 20);
        if (stop.stop_requested() || std::chrono::steady_clock::now() >= deadline || output.size() > 4 * 1024 * 1024) {
            // Only read/check/lifecycle commands run here; applying belongs to the detached UI.
            TerminateProcess(child.hProcess, 1);
            WaitForSingleObject(child.hProcess, 1000);
            result.error = stop.stop_requested() ? "CyInstaller request cancelled" : "CyInstaller request exceeded its limits";
            break;
        }
    }
    DWORD code {};
    GetExitCodeProcess(child.hProcess, &code);
    CloseHandle(reader);
    CloseHandle(child.hProcess);
    return result.error.empty() ? parseResult(static_cast<int>(code), output) : result;
}
Service::Service(bool disabled, std::filesystem::path root) : root_(std::move(root)), disabled_(disabled) {
    const auto engine = root_ / L"_cyinstall";
    std::error_code ec;
    if (std::filesystem::exists(engine, ec)) {
        try {
            const auto locator = readJson(engine / L"app-install.json");
            const bool portable = app_paths::portable(root_);
            if (portable) app_paths::portableReceipt(root_);
            const auto scope = locator.at("scope").get<std::string>();
            scope_ = std::wstring(scope.begin(), scope.end());
            managed_ = std::filesystem::is_regular_file(engine / L"cyinstall.exe")
                && std::filesystem::is_regular_file(engine / L"cyinstall-ui.exe")
                && readJson(engine / L"cyinstaller.json").at("app").at("id") == appId
                && locator.at("app_id") == appId
                && (scope_ == L"user" || scope_ == L"machine")
                && (portable || (!locator.value("portable", false)
                    && std::filesystem::equivalent(root_, std::filesystem::u8path(locator.at("install_dir").get<std::string>()))));
        } catch (...) {}
        if (!managed_) result_.error = "CyInstaller installation is incomplete; run the trusted setup to repair it";
    }
    phase_ = managed_ && !disabled_ ? "ready" : result_.error.empty() ? "unmanaged" : "error";
}
Service::~Service() {
    stop_.request_stop();
    if (pending_.valid()) pending_.wait();
    if (ui_) CloseHandle(ui_);
}
bool Service::begin(std::string operation, std::vector<std::wstring> args) {
    if (!managed_ || disabled_ || busy()) return false;
    operation_ = std::move(operation);
    phase_ = operation_;
    if (!app_paths::portable(root_)) args.insert(args.begin(), {L"--scope", scope_});
    const auto root = root_;
    pending_ = std::async(std::launch::async, [root, args = std::move(args), token = stop_.get_token()] {
        return run(root, args, token);
    });
    return true;
}
void Service::start(std::string updatedFrom) {
    updatedFrom_ = std::move(updatedFrom);
    if (!startupDone_) begin("startup", {L"startup"});
}
bool Service::check(bool automatic) {
    if (!startupDone_) return false;
    return begin("check", automatic ? std::vector<std::wstring>{L"check", L"--auto"} : std::vector<std::wstring>{L"check"});
}
bool Service::launch(std::wstring mode) {
    if (!managed_ || disabled_ || busy()) return false;
    const auto executable = root_ / L"_cyinstall/cyinstall-ui.exe";
    std::vector<std::wstring> args;
    if (mode == L"startup") args = {L"startup"};
    else args = {L"update", L"ui"};
    if (!app_paths::portable(root_)) args.insert(args.begin(), {L"--scope", scope_});
    args.insert(args.end(), {L"--wait-pid", std::to_wstring(GetCurrentProcessId()), L"--relaunch"});
    auto line = commandLine(executable, args);
    STARTUPINFOW startup {sizeof(startup)};
    PROCESS_INFORMATION child {};
    // The engine relocates its window to TEMP before it can replace itself. Track
    // the entire process family, rather than treating that relay's exit as "Later".
    // No KILL_ON_JOB_CLOSE: the updater must survive the application closing.
    HANDLE family = CreateJobObjectW(nullptr, nullptr);
    if (!family) { result_.error = "Cannot track the CyInstaller window"; phase_ = "error"; return false; }
    DWORD flags = CREATE_SUSPENDED | CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB;
    BOOL launched = CreateProcessW(executable.c_str(), line.data(), nullptr, nullptr, FALSE, flags,
        nullptr, executable.parent_path().c_str(), &startup, &child);
    if (!launched) launched = CreateProcessW(executable.c_str(), line.data(), nullptr, nullptr, FALSE,
        flags & ~CREATE_BREAKAWAY_FROM_JOB, nullptr, executable.parent_path().c_str(), &startup, &child);
    if (!launched) { CloseHandle(family); result_.error = "Cannot open the installed CyInstaller window"; phase_ = "error"; return false; }
    if (!AssignProcessToJobObject(family, child.hProcess)) {
        TerminateProcess(child.hProcess, 1);
        CloseHandle(child.hThread);
        CloseHandle(child.hProcess);
        CloseHandle(family);
        result_.error = "Cannot track the CyInstaller relay";
        phase_ = "error";
        return false;
    }
    ResumeThread(child.hThread);
    CloseHandle(child.hThread);
    CloseHandle(child.hProcess);
    ui_ = family;
    phase_ = "window";
    return true;
}
bool Service::openWindow() {
    if (!managed_ || disabled_) {
        if (result_.error.empty()) result_.error = "Install CyWinTask with its trusted CyInstaller setup to enable updates";
        return false;
    }
    if (!startupDone_) {
        requestedWindow_ = true;
        if (operation_.empty()) begin("startup", {L"startup"});
        return true;
    }
    return launch(L"update");
}
void Service::poll(bool healthy) {
    if (ui_) {
        JOBOBJECT_BASIC_ACCOUNTING_INFORMATION activity {};
        if (QueryInformationJobObject(ui_, JobObjectBasicAccountingInformation, &activity, sizeof(activity), nullptr)
            && activity.ActiveProcesses == 0) { CloseHandle(ui_); ui_ = nullptr; phase_ = "ready"; }
        else return;
    }
    if (pending_.valid() && pending_.wait_for(std::chrono::seconds(0)) == std::future_status::ready) {
        const auto completed = operation_;
        operation_.clear();
        try { result_ = pending_.get(); } catch (const std::exception& ex) { result_.error = ex.what(); }
        if (!result_.ok()) { phase_ = "error"; return; }
        phase_ = result_.code == 100 || result_.code == 102 ? "available" : "ready";
        if (completed == "startup") {
            startupDone_ = true;
            if (result_.code == 103) { closeRequested_ = launch(L"startup"); return; }
        }
        if (completed == "confirm") confirmed_ = true;
    }
    if (!managed_ || disabled_ || busy() || !startupDone_ || closeRequested_ || phase_ == "error") return;
    if (!confirmed_ && healthy) { begin("confirm", {L"confirm"}); return; }
    if (requestedWindow_) { requestedWindow_ = false; launch(L"update"); return; }
    const auto now = std::chrono::steady_clock::now();
    if (confirmed_ && (!autoChecked_ || now >= nextCheck_)) {
        autoChecked_ = true;
        nextCheck_ = now + std::chrono::hours(1);
        check(true);
    }
}
}
