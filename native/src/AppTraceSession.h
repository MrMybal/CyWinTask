#pragma once
#include <cymcp/insight.hpp>
#if CYMCP_INSIGHT_ENABLED
#include <CyInsightLib/CyInsight.hpp>
#include <cstdlib>
#include <cstdio>
#endif

// Exactly one session in each executable, before its services and worker threads.
// Destruction runs after those services have joined; no library owns a session.
class AppTraceSession {
#if CYMCP_INSIGHT_ENABLED
    cyi::Session session_;
#endif
public:
    AppTraceSession() {
#if CYMCP_INSIGHT_ENABLED
        if (const char* path = std::getenv("CYWINTASK_TRACE_FILE"); path && *path) {
            cyi::Config config;
            config.file = path;
            std::string error;
            if (!session_.Start(config, error))
                std::fputs("CyWinTask: trace capture unavailable\n", stderr);
        }
#endif
    }
};
