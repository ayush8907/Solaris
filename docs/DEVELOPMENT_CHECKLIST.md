**Region CNN update** — Two independently trained models are available in Image Classifier. Older unavailable-weight notes refer to the upstream integration. See [evaluation](MODEL_CARD.md). Verified 24 backend tests, 2 frontend tests, production build, archived and manual uploads in Edge. No hardware integration.

# Implementation status

- [x] Read SRS, inspect empty workspace, reference tree, notebooks and model pointers.
- [x] Install local runtime, validate feeds, connect dashboard, test and build.
- [x] FR-01–04, 08, 11–21, 23–30 implemented for the weather-driven simulator. Scoring excludes CNN results and bulletins. Manual override and time-based hysteresis work. Telemetry is illustrative.
- [ ] FR-05, 09, 10, 22 partial. Previews, inference adapter, score display, comparison logic and attempt history exist. Verified preprocessing parity and successful prediction records are missing.
- [ ] FR-06 and 07 blocked pending permitted models and real inference verification. Acceptance criteria 5–6 remain open.
- [ ] FR-31 partial. Recorded complete weather assessments replay at fixed intervals without original event timing.
- [ ] FR-32–34 deferred. No heatmaps, multiple profiles or hardware interface.
- [ ] Remaining specification gaps include normalized persistence, separate WebSocket message types, explicit database failure recovery, automated backup, validated alert relevance, model integration and performance validation. See TEST_REPORT.md for exact coverage.

