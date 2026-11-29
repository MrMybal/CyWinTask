#pragma once
#include <cymcp/core.hpp>
#include <filesystem>
#include <future>
#include <memory>
#include <stop_token>
#include <string>
#include <vector>

namespace app_update {
inline constexpr const char* appId = "mrmybal.cywintask";
struct Result {
    int code = -1;
    cymcp::Json event;
    std::string error;
    bool ok() const { return error.empty() && (code == 0 || code == 100 || code == 102 || code == 103); }
};
std::filesystem::path installationRoot();
Result run(const std::filesystem::path& root, const std::vector<std::wstring>& arguments,
           std::stop_token stop = {});
Result parseResult(int code, const std::string& output);
std::wstring commandLine(const std::filesystem::path&, const std::vector<std::wstring>&);

class Service {
public:
    explicit Service(bool disabled = false, std::filesystem::path root = installationRoot());
    ~Service();
    void start(std::string updatedFrom = {});
    void poll(bool healthy);
    bool check(bool automatic = false);
    bool openWindow();
    bool managed() const { return managed_; }
    bool busy() const { return !operation_.empty() || ui_ != nullptr; }
    bool closeRequested() const { return closeRequested_; }
    const std::string& phase() const { return phase_; }
    const Result& result() const { return result_; }
    const std::string& updatedFrom() const { return updatedFrom_; }
private:
    bool launch(std::wstring mode);
    bool begin(std::string operation, std::vector<std::wstring> arguments);
    std::filesystem::path root_;
    std::future<Result> pending_;
    std::stop_source stop_;
    void* ui_ = nullptr;
    std::string operation_, phase_, updatedFrom_;
    std::wstring scope_;
    Result result_;
    bool managed_ = false, disabled_ = false, startupDone_ = false, confirmed_ = false;
    bool autoChecked_ = false, closeRequested_ = false, requestedWindow_ = false;
    std::chrono::steady_clock::time_point nextCheck_;
};
}
