**Region CNN update** — Two independently trained models are available in Image Classifier. Older unavailable-weight notes refer to the upstream integration. See [evaluation](MODEL_CARD.md). Verified 24 backend tests, 2 frontend tests, production build, archived and manual uploads in Edge. No hardware integration.

# Verification on Windows

Python 3.11.18, Node 24.14.1, Vite 7.3.8. Final runs passed 16 pytest cases, two Vitest cases and the production build. Starlette warned about future HTTPX TestClient compatibility. Vite ignored Lucide client directives and warned about a 1.62 MB JS bundle (454 KB gzip). Native config loading avoids sandbox errors scanning parent directories.

- TC-01/02 blocked by missing authorized weights. No inference latency or accuracy result.
- TC-03/04 passed invalid upload and unavailable-model checks, including combined preview and SQLite records.
- TC-05 partial. NASA retrieval worked, outage not injected.
- TC-06/07 passed cached-state and invalid feed tests. Network outage not exercised end to end.
- TC-08–15 passed mode, recovery, hysteresis, override and unavailable-data checks. The first radiation fixture reached safe mode. A 30 pfu synthetic case now covers protection.
- TC-16 passed the frontend disagreement utility test only. No real paired inference.
- TC-17 and TC-19 passed event persistence, CSV and isolation tests. Historical replay, invalid settings and foreign-origin commands also tested.
- TC-18 WebSocket delivery worked. Forced reconnect not tested.
- TC-20 production build passed.

A headless Edge smoke test opened all seven views, started, paused and resumed a scenario, commanded safe mode and returned to observations. Final navigation to canvas took 586 ms. Twenty local status reads took 3–51 ms. Frame rate and hardware memory requirements were not benchmarked. Live checks retrieved both NASA images and Kp, X-ray, ≥10 MeV proton, wind, density, Bz, alerts and scales. The two proposed solar-wind products returned HTTP 404. The implementation uses the verified /json/rtsw/ feeds. Feed availability can change.
Update: 17 backend and 2 frontend tests passed, build passed. Edge recognized a re-uploaded NOAA SUVI PNG and showed the corresponding measured values and experimental score. No image-based CNN inference.

