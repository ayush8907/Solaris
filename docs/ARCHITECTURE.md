**Region CNN update** — Two independently trained models are available in Image Classifier. Older unavailable-weight notes refer to the upstream integration. See [evaluation](MODEL_CARD.md). Verified 24 backend tests, 2 frontend tests, production build, archived and manual uploads in Edge. No hardware integration.

# Data flow and interpretation

FastAPI runs a single asyncio scheduler, HTTPX fetches feeds with two retries, and SQLAlchemy Core commits SQLite records. A timestamped JSON journal indexed by kind and context stores events, snapshots, settings, source health, prediction attempts and states. A separate metric/time primary key deduplicates weather samples. This compact schema omits the SRS normalized tables and relational evidence keys. Image cache files are SHA-256 named and older unreferenced images expire after seven days. Stop the service before copying data. Journal and sample retention are unbounded.

React uses a same-origin WebSocket, REST commands, Recharts and React Three Fiber. The Earth limb is a stylized background. All telemetry is simulated. Each tick is two seconds at 1×. Replay uses up to 200 recent risk records, skips incomplete assessments and recomputes using current thresholds. Simulation history is pooled across runs. Synthetic scenarios hold their inputs until reset except recovery, which changes after three frames. Historical replay pauses at its final frame. Feed refresh continues independently.

## Sources and local freshness assumptions

NASA SDO latest 1024 HMIIC and HMIB JPEGs refresh every 300 seconds. Acquisition times are unknown, so image freshness means retrieval age. NOAA SWPC refreshes every 60 seconds. Kp uses a six-hour window from interval start, GOES ≥10 MeV protons 30 minutes, bulletins 24 hours, others 15 minutes. Recent bulletins may have expired. G/S/R scales and bulletins are contextual only. Wind uses active good-quality RTSW one-minute proton density, speed and GSM Bz. GOES long-channel flux uses 0.1–0.8 nm. Thresholds are local choices, independent of official NOAA scales.

## Weather rule v1

Clamp each rounded component to 0–100. Flare uses 25 × (log10 of X-ray W/m² + 7). Radiation uses 20 × (log10 of proton pfu + 1). Zero flux gives zero. Geomagnetic uses ten times Kp plus positive excess speed over 500 divided by 50, southward Bz beyond 5 nT, and density above 15 divided by 5. Missing optional terms contribute nothing. The largest component times sensitivity gives the capped score. Missing fresh Kp, X-ray or proton flux holds the previous operating mode. Escalation is immediate at 20, 40 and 60. At 80 severity becomes critical. Reductions require three consecutive ticks three points below the previous threshold. Recovery takes three more quiet ticks. This is elapsed simulation time, not independent scientific samples. There is no separately configurable cooldown. No alert parsing, CNN weighting or validated orbit model enters this score.

