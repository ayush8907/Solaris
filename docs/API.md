# Local interfaces

Open http://127.0.0.1:8000/docs for request schemas. Dynamic path dispatch supports the SRS section 13 paths. Prefix REST calls with /api. Use GET system/status for a complete snapshot including source URLs, UTC times, units, simulation, settings and current events. GET weather/history returns arrays by metric. GET events/export?format=csv or format=json exports up to 50,000 events for the selected context. Historical reads default to 200 records except event lists (1,000) and weather charts (300 per metric). Prediction history includes uploads.

POST simulation/start with {"name":"Severe flare"} or {"name":"Historical observations"}. POST simulation/pause, simulation/resume or simulation/reset with {}. POST satellite/command with {"command":"ENTER_SAFE_MODE"} and satellite/auto-mode with {"enabled":true}. Use GET settings then PUT the complete object. Refresh intervals take effect on the next scheduling cycle. Solar and weather refresh requests schedule asynchronous jobs.

POST predict/continuum or predict/magnetogram with a multipart file field. For predict/combined use continuum and magnetogram fields. PNG and JPEG only, 8 MB per file and 17 million pixels by default. Check each returned status before reading label, score and ms. Unavailable models return a preview and reason. The UI uses uploads and automatic solar processing separately.

ws://127.0.0.1:8000/ws/mission sends telemetry_update snapshots each second with timestamp, data_mode and payload. The client retries disconnections every two seconds. Event-specific WebSocket messages are not implemented. Localhost only, no authentication. Environment settings are read from the process, see backend/.env.example.
GET /api/regions/status and GET /api/regions/history return model readiness and recent analyses. POST /api/regions/classify accepts multipart continuum and magnetogram images. The response contains predictions and an advisory. No control action is issued.
