# FFC CPU telemetry

Open the CPU telemetry link on GitHub Pages. The page loads a saved capture, then checks the public ffc-telemetry branch every minute while visible. GitHub caches responses. The capture timestamp identifies the latest measurement. The chart retains up to 48 captures.

From the FFC workspace run `python3 telemetry/collect.py` to generate a local snapshot. Run `python3 -m http.server --directory telemetry 8080 --bind 127.0.0.1` to preview it. The page selects the newer of the local snapshot and published feed.

The installed WSL user timer runs daily at 04:15 local time. Inspect it with `systemctl --user status ffc-telemetry.timer`. Run an extra capture and publish it with `systemctl --user start ffc-telemetry.service`. Stop scheduled publication with `systemctl --user disable --now ffc-telemetry.timer`. The service requires the pinned binary digest, user-only perf recording, an idle Stage05 lock and an authenticated GitHub CLI. Review changed binaries before updating FFC_PROFILE_SHA.

Each root-to-leaf stack contributes its count to every frame on its path and once to its leaf for self time. The FFC filter includes stacks with a visible findmax_ffc or ffc_ symbol. Unresolved leaves remain in the denominator. Inlining, missing frames, sparse samples and profiling overhead limit interpretation. These captures do not establish parser speed, wall-clock latency, pipeline-slot shares or an optimization verdict.
