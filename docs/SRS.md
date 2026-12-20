# SOFTWARE REQUIREMENTS SPECIFICATION

# FlareSight AI
### AI-Based Autonomous Satellite Defense System

**Version:** 1.0  
**Document status:** Proposed development specification  
**Development environment:** VS Code with Codex  
**Application type:** AI-powered full-stack web application  
**Target platform:** Desktop web browser  
**Reference:** https://github.com/adakilinc/FlareSight-AI

---

# 1. Introduction

## 1.1 Project Overview

FlareSight AI is an artificial intelligence-powered space weather monitoring, solar activity analysis and autonomous satellite protection simulation platform.

The system integrates solar imagery from NASA's Solar Dynamics Observatory (SDO), space weather observations from NOAA, convolutional neural networks, an experimental risk assessment engine and an interactive 3D satellite simulation.

The platform analyses solar activity, identifies potential environmental hazards, assesses their implications for satellite operations and autonomously executes simulated protective actions.

## 1.2 Purpose

The purpose of FlareSight AI is to demonstrate how artificial intelligence and autonomous decision-making can improve satellite operational resilience against hazardous space weather conditions.

The system aims to reduce the dependence on manual monitoring and demonstrate faster, explainable responses to changing environmental conditions.

## 1.3 Project Objectives

- Monitor solar activity using near-real-time scientific data.
- Analyse solar continuum and magnetogram images using CNN models.
- Identify potentially hazardous solar magnetic configurations.
- Monitor geomagnetic disturbances and radiation conditions.
- Generate explainable experimental satellite risk assessments.
- Automate simulated satellite protection decisions.
- Visualise satellite responses through an interactive 3D environment.
- Maintain historical records of observations, predictions and decisions.
- Provide a functional mission-control platform for demonstration and research.

## 1.4 Intended Users

- Space research organisations.
- Satellite operators.
- Aerospace engineering companies.
- Space weather researchers.
- Satellite mission-control personnel.
- Aerospace engineering students.
- Educational and research institutions.

The initial version is intended for research, education and hackathon demonstrations rather than operational spacecraft control.

---

# 2. Problem Statement

## 2.1 Primary Problem

Satellites operating in Earth's orbit are continuously exposed to unpredictable space weather conditions caused by solar activity.

Solar flares, solar energetic particle events and coronal mass ejections can disrupt satellite electronics, communication systems, navigation services and other critical spacecraft subsystems.

Although space weather monitoring and forecasting systems already exist, accurately determining the operational risk to an individual satellite and autonomously selecting an appropriate protective response remains challenging.

## 2.2 Major Problems Identified

| ID | Problem | Potential Impact |
|---|---|---|
| PS-01 | Unpredictable solar activity | Reduced preparation time |
| PS-02 | Radiation exposure | Electronic component degradation |
| PS-03 | Geomagnetic disturbances | Increased orbital drag and operational disruption |
| PS-04 | Solar energetic particle events | Electronic faults and data corruption |
| PS-05 | Communication disturbances | Temporary communication degradation |
| PS-06 | Dependence on human monitoring | Delayed operational decisions |
| PS-07 | Fragmented scientific data sources | Difficulty assessing combined hazards |
| PS-08 | Limited satellite-specific risk assessment | Inappropriate or unnecessary responses |
| PS-09 | Limited autonomous protection capabilities | Increased operational vulnerability |
| PS-10 | False alarms and uncertain forecasts | Unnecessary interruption of satellite services |
| PS-11 | Limited explainability of automated decisions | Reduced operator confidence |
| PS-12 | Communication and data availability failures | Incomplete situational awareness |

## 2.3 Existing System Limitations

Existing space weather forecasting and satellite protection technologies include ground-based monitoring systems, scientific forecasting models, radiation-resistant electronics and spacecraft safe-mode mechanisms.

However, the following challenges remain:

- Forecasting uncertainty.
- Limited prediction accuracy for individual solar events.
- Delayed or incomplete scientific observations.
- Difficulty combining multiple environmental hazards.
- Satellite-specific differences in vulnerability.
- Dependence on mission-specific protection procedures.
- Difficulty validating autonomous decisions under unfamiliar conditions.

FlareSight AI focuses on integrating these fragmented capabilities into an explainable experimental software platform.

---

# 3. Proposed Solution

## 3.1 Solution Overview

FlareSight AI proposes an integrated AI-based satellite risk monitoring and autonomous response simulation system.

The platform consists of six major operational layers:

1. Scientific data acquisition.
2. AI-based solar image analysis.
3. Space weather hazard assessment.
4. Satellite-specific risk assessment.
5. Autonomous decision-making.
6. Satellite response simulation and visualisation.

## 3.2 Core Solution Components

| Component | Responsibility |
|---|---|
| NASA Integration | Acquire solar imagery |
| NOAA Integration | Acquire space weather measurements |
| Continuum CNN | Analyse optical solar imagery |
| Magnetogram CNN | Analyse solar magnetic field imagery |
| Risk Assessment Engine | Evaluate environmental hazards |
| Decision Engine | Select simulated protective responses |
| Satellite Simulator | Execute and visualise simulated actions |
| Mission Dashboard | Present observations and operational status |
| Database | Store historical observations and events |

## 3.3 Expected Outcomes

- Unified space weather monitoring.
- Automated solar image classification.
- Faster experimental hazard assessment.
- Explainable satellite protection decisions.
- Reduced manual intervention within the simulation.
- Historical analysis of environmental conditions.
- Demonstration of autonomous spacecraft operational responses.

---

# 4. Solution Implementation Methodology

## 4.1 Step 1 — Scientific Data Collection

The backend shall retrieve solar images from verified NASA SDO/HMI sources.

Required image types:

- HMI continuum images.
- HMI magnetogram images.

The backend shall also retrieve NOAA space weather observations:

- Planetary Kp index.
- GOES X-ray flux.
- Solar energetic proton flux.
- Solar wind speed.
- Solar wind density.
- Interplanetary magnetic field Bz.
- Active space weather alerts.
- Geomagnetic storm scale.
- Solar radiation storm scale.
- Radio blackout scale.

Every observation shall contain its source, observation timestamp, retrieval timestamp and data availability status.

## 4.2 Step 2 — Data Preprocessing

The collected images shall undergo preprocessing according to the requirements of the respective CNN models.

Processing operations may include:

- Image validation.
- Solar disk cropping.
- Image resizing.
- Background masking.
- Pixel normalisation.
- Colour channel conversion.
- Tensor conversion.
- Batch dimension creation.

The exact preprocessing requirements must be extracted from the reference repository's notebooks and verified against the pretrained model input signatures.

Numerical space weather data shall undergo:

- Missing-value handling.
- Timestamp normalisation.
- Unit validation.
- Duplicate removal.
- Invalid observation filtering.

## 4.3 Step 3 — AI-Based Solar Activity Analysis

Two independent CNN models shall analyse the collected solar imagery.

### Model A: Continuum CNN

Input:

- Preprocessed solar continuum image.

Processing:

- Extraction of visual solar features.
- Analysis of sunspot configurations.
- Classification according to the trained model's class mapping.

Output:

- Predicted class.
- Model output score.
- Inference timestamp.
- Processing duration.

### Model B: Magnetogram CNN

Input:

- Preprocessed solar magnetogram image.

Processing:

- Analysis of magnetic field patterns.
- Extraction of magnetic configuration features.
- Classification according to the trained model's class mapping.

Output:

- Predicted class.
- Model output score.
- Inference timestamp.
- Processing duration.

### Model Output Interpretation

The original project describes Alpha and Beta magnetic classifications.

Alpha represents a unipolar magnetic configuration, while Beta represents a bipolar configuration.

These classifications shall be treated as solar magnetic activity indicators rather than direct predictions of future solar flare occurrence.

The system shall not present model confidence as a scientifically validated solar flare probability.

## 4.4 Step 4 — Multi-Source Hazard Assessment

The risk assessment engine shall combine:

- Continuum CNN results.
- Magnetogram CNN results.
- NOAA X-ray observations.
- NOAA proton flux observations.
- Geomagnetic activity.
- Solar wind measurements.
- Active space weather alerts.
- Observation freshness.
- Satellite configuration.

The system shall evaluate three distinct hazard categories:

1. Solar flare-related disturbances.
2. Solar radiation hazards.
3. Geomagnetic disturbances.

Each hazard shall be assessed independently before generating an overall experimental risk assessment.

## 4.5 Step 5 — Satellite Risk Classification

The system shall support five experimental risk levels.

| Risk Level | Experimental Score |
|---|---|
| LOW | 0–19 |
| MODERATE | 20–39 |
| HIGH | 40–59 |
| SEVERE | 60–79 |
| CRITICAL | 80–100 |

The score ranges are proposed application-level thresholds, not scientifically validated NOAA classifications.

Official NOAA scales shall be displayed separately.

The engine shall provide an explanation describing the observations that contributed to each assessment.

When critical observations are unavailable, the engine shall return DATA_UNAVAILABLE or a clearly identified incomplete assessment.

## 4.6 Step 6 — Autonomous Decision-Making

The decision engine shall determine an appropriate simulated satellite operating mode based on the experimental risk assessment.

| Risk Condition | Satellite Mode |
|---|---|
| Low | NORMAL |
| Moderate | CAUTION |
| High | PROTECTION |
| Severe or critical | SAFE_MODE |
| Sustained improvement | RECOVERY |
| Insufficient data | DATA_UNAVAILABLE |

The decision engine shall include:

- Configurable thresholds.
- State transition validation.
- Recovery conditions.
- Transition cooldown periods.
- Hysteresis to prevent repeated switching.
- Manual override.
- Automatic event logging.
- Human-readable decision explanations.

## 4.7 Step 7 — Satellite Protection Simulation

The selected operating mode shall trigger simulated changes in satellite behaviour.

### NORMAL

- Payload systems active.
- Communication systems active.
- Standard simulated power consumption.
- Normal monitoring frequency.

### CAUTION

- Increased monitoring frequency.
- Preparation for simulated protective operations.
- Warning indicators activated.

### PROTECTION

- Selected non-essential payloads suspended.
- Increased diagnostic monitoring.
- Simulated power consumption adjustments.

### SAFE_MODE

- Non-essential payloads disabled.
- Essential communication maintained.
- Essential power systems maintained.
- Emergency events recorded.

### RECOVERY

- Simulated subsystem diagnostics.
- Gradual restoration of payload operations.
- Return to normal operation after recovery conditions are satisfied.

### DATA_UNAVAILABLE

- Display data availability warning.
- Prevent unsupported risk conclusions.
- Retain the previous simulated operating state unless a manual simulation command is issued.

Solar panel folding may be included as a visual demonstration inspired by the reference project. It shall not be described as a proven method of protecting spacecraft electronics from radiation.

## 4.8 Step 8 — Visualisation and Event Recording

All observations, predictions, risk assessments and simulated decisions shall be displayed on the mission-control dashboard.

The database shall maintain historical records for analysis, replay and reporting.

---

# 5. Project Scope

## 5.1 In Scope

- NASA solar image integration.
- NOAA space weather integration.
- CNN model inference.
- Image preprocessing.
- Experimental hazard assessment.
- Autonomous satellite decision engine.
- Interactive 3D satellite simulation.
- Live and cached data visualisation.
- Historical data analytics.
- Alert management.
- Mission event logging.
- Historical and synthetic scenario replay.
- Local database.
- REST API.
- WebSocket-based updates.
- Technical documentation.

## 5.2 Out of Scope for MVP

- Real spacecraft command transmission.
- Physical CubeSat deployment.
- Physical LEGO satellite integration.
- Certified spacecraft protection mechanisms.
- Production-grade solar flare forecasting.
- Commercial subscription management.
- Multi-organisation authentication.
- Production cloud infrastructure.
- Satellite fleet management.

---

# 6. System Architecture

## 6.1 Architectural Approach

The system shall follow a modular client-server architecture.

The frontend shall communicate with the backend through REST APIs and WebSocket connections.

The backend shall manage external data acquisition, model inference, risk assessment, satellite simulation and database operations.

## 6.2 Architecture Flow

```text
NASA SDO / HMI          NOAA SWPC
       |                    |
       v                    v
 Solar Image Service    Weather Service
       |                    |
       v                    |
 Image Preprocessing        |
       |                    |
       v                    |
 Continuum CNN              |
 Magnetogram CNN            |
       |                    |
       +---------+----------+
                 |
                 v
       Hazard Assessment Engine
                 |
                 v
       Satellite Risk Assessment
                 |
                 v
       Autonomous Decision Engine
                 |
                 v
        Satellite State Machine
                 |
       +---------+----------+
       |                    |
       v                    v
   SQLite Database      REST / WebSocket
                            |
                            v
                     React Frontend
                            |
             +--------------+-------------+
             |              |             |
          Dashboard      Analytics    3D Satellite
```

## 6.3 Architecture Layers

| Layer | Responsibility |
|---|---|
| Presentation | Dashboard and user interaction |
| Communication | REST API and WebSocket |
| Application | Business logic and orchestration |
| Intelligence | CNN inference and risk assessment |
| Simulation | Satellite state and telemetry |
| Integration | NASA and NOAA services |
| Persistence | Database and cached files |

---

# 7. Technical Requirements

## 7.1 Technology Stack

| Category | Technology |
|---|---|
| Frontend | React.js, Vite |
| Styling | Tailwind CSS |
| Icons | Lucide React |
| Charts | Recharts |
| 3D Visualisation | Three.js, React Three Fiber, Drei |
| Backend | Python, FastAPI |
| API Server | Uvicorn |
| Data Validation | Pydantic |
| HTTP Client | HTTPX |
| AI Framework | TensorFlow, Keras |
| Image Processing | OpenCV, Pillow |
| Numerical Processing | NumPy, Pandas |
| Machine Learning Utilities | Scikit-learn |
| Database | SQLite |
| ORM | SQLAlchemy |
| Real-Time Communication | WebSocket |
| Testing | Pytest, Vitest |
| Version Control | Git, GitHub |
| IDE | VS Code |
| AI Development Assistant | Codex |

## 7.2 Hardware Requirements

| Component | Minimum | Recommended |
|---|---|---|
| Processor | Quad-core CPU | Modern Intel i5 / Ryzen 5 or better |
| RAM | 8 GB | 16 GB |
| Storage | 5 GB free | 15 GB free |
| GPU | Not mandatory for inference | Compatible NVIDIA GPU for training |
| Internet | Required for live data | Stable broadband |

Actual model memory requirements shall be verified during implementation.

## 7.3 Software Requirements

- Windows 10 or Windows 11.
- Python 3.10 or 3.11, subject to TensorFlow compatibility.
- Compatible Node.js LTS version.
- npm.
- Git.
- VS Code.
- Codex extension.
- Modern WebGL-compatible browser.
- Python virtual environment.

---

# 8. Functional Requirements

Priority definitions:

- P0: Mandatory for MVP.
- P1: Important enhancement.
- P2: Future or optional functionality.

| ID | Functional Requirement | Priority |
|---|---|---|
| FR-01 | Retrieve solar continuum imagery | P0 |
| FR-02 | Retrieve solar magnetogram imagery | P0 |
| FR-03 | Retrieve NOAA observations | P0 |
| FR-04 | Validate and cache external data | P0 |
| FR-05 | Preprocess solar images | P0 |
| FR-06 | Execute continuum CNN inference | P0 |
| FR-07 | Execute magnetogram CNN inference | P0 |
| FR-08 | Support manual image uploads | P0 |
| FR-09 | Display model output scores | P0 |
| FR-10 | Detect disagreement between models | P0 |
| FR-11 | Generate individual hazard assessments | P0 |
| FR-12 | Generate experimental overall risk score | P0 |
| FR-13 | Explain risk assessment results | P0 |
| FR-14 | Determine simulated satellite mode | P0 |
| FR-15 | Execute automatic state transitions | P0 |
| FR-16 | Support manual simulation override | P0 |
| FR-17 | Render interactive 3D satellite | P0 |
| FR-18 | Display simulated satellite telemetry | P0 |
| FR-19 | Display mission-control dashboard | P0 |
| FR-20 | Generate mission alerts | P0 |
| FR-21 | Maintain observation history | P0 |
| FR-22 | Maintain prediction history | P0 |
| FR-23 | Maintain satellite event history | P0 |
| FR-24 | Handle external API failures | P0 |
| FR-25 | Display data freshness indicators | P0 |
| FR-26 | Support synthetic scenario replay | P0 |
| FR-27 | Display historical weather charts | P1 |
| FR-28 | Export mission history | P1 |
| FR-29 | Support configurable risk thresholds | P1 |
| FR-30 | Support WebSocket updates | P1 |
| FR-31 | Support historical event replay | P1 |
| FR-32 | Provide model explainability heatmaps | P2 |
| FR-33 | Support multiple satellite profiles | P2 |
| FR-34 | Support physical hardware simulation | P2 |

---

# 9. Frontend Requirements

## 9.1 Page 1 — Mission Control Dashboard

The dashboard shall serve as the central operational interface.

Required components:

- Current satellite operating mode.
- Overall experimental risk level.
- Current Kp index.
- X-ray flux.
- Solar wind speed.
- Radiation observations.
- Latest continuum image.
- Latest magnetogram image.
- CNN classification results.
- Interactive satellite preview.
- Latest mission alerts.
- Data source health indicators.
- Observation timestamps.

## 9.2 Page 2 — Solar Intelligence

Required components:

- Continuum image viewer.
- Magnetogram image viewer.
- Original and processed image comparison.
- Image upload functionality.
- Run inference button.
- Model classification results.
- Model output scores.
- Model agreement indicator.
- Inference processing duration.
- Model availability status.

Optional functionality:

- Grad-CAM visualisation.
- Historical prediction comparison.

## 9.3 Page 3 — Space Weather Analytics

Required charts:

- Kp index over time.
- X-ray flux over time.
- Solar wind speed over time.
- Solar wind density over time.
- Magnetic field Bz over time.
- Proton flux over time.
- Experimental risk score history.

Charts shall display units, source attribution and UTC timestamps.

## 9.4 Page 4 — Satellite Control Centre

Required components:

- Large interactive 3D satellite.
- Satellite operating mode.
- Simulated battery level.
- Simulated temperature.
- Simulated power consumption.
- Payload status.
- Communication status.
- Solar panel status.
- Automatic mode toggle.
- Manual simulation controls.
- Decision explanation panel.
- Command history.

## 9.5 Page 5 — Alerts and Mission History

Required components:

- Event timeline.
- Alert severity.
- Event description.
- Triggering observations.
- Previous satellite mode.
- New satellite mode.
- Event timestamp.
- Automatic or manual execution indicator.
- Event filtering.
- CSV and JSON export.

## 9.6 Page 6 — Simulation and Event Replay

Required scenarios:

- Quiet solar conditions.
- Moderate solar activity.
- Severe solar flare scenario.
- Geomagnetic storm scenario.
- Radiation hazard scenario.
- API failure scenario.
- Model disagreement scenario.
- Satellite recovery scenario.

Controls:

- Start.
- Pause.
- Resume.
- Reset.
- Playback speed.

Synthetic data must be visibly labelled.

## 9.7 Page 7 — System Settings

Required components:

- Data refresh configuration.
- Risk threshold configuration.
- Simulation settings.
- Model availability.
- NASA connection status.
- NOAA connection status.
- Database health.
- Last successful retrieval.
- Restore default settings.

## 9.8 UI/UX Requirements

Design direction:

- Professional aerospace mission-control interface.
- Dark charcoal background.
- Graphite panels.
- White and muted grey typography.
- Orange and amber accent colours.
- Green normal-operation indicators.
- Red critical-warning indicators.
- Minimal decorative effects.
- Responsive desktop-first layout.
- Persistent sidebar navigation.

Avoid generic purple AI gradients, excessive glassmorphism and non-functional interface elements.

All pages shall support loading, error, empty and unavailable-data states.

---

# 10. Backend Requirements

## 10.1 Backend Framework

FastAPI shall be used to develop the backend application.

Responsibilities:

- External API integration.
- Image retrieval and caching.
- Image preprocessing.
- AI inference.
- Risk assessment.
- Satellite simulation.
- Database management.
- Event generation.
- REST API management.
- WebSocket communication.
- Error handling.

## 10.2 Backend Services

| Service | Responsibility |
|---|---|
| nasa_service.py | NASA image retrieval |
| noaa_service.py | NOAA observations |
| preprocessing.py | Model-specific image processing |
| inference_service.py | CNN model management |
| hazard_engine.py | Individual hazard assessment |
| risk_engine.py | Experimental satellite risk assessment |
| satellite_engine.py | Satellite state transitions |
| telemetry_service.py | Simulated telemetry |
| simulation_engine.py | Scenario execution |
| event_service.py | Alert and event generation |
| scheduler.py | Periodic data refresh |
| websocket_manager.py | Live frontend updates |

## 10.3 Background Processing

The backend shall execute scheduled tasks for:

- Refreshing external observations.
- Retrieving updated solar images.
- Running inference on new images.
- Recalculating risk assessments.
- Updating satellite simulation states.
- Broadcasting updates.
- Cleaning expired cached data.

Suggested MVP polling intervals:

| Task | Default Interval |
|---|---|
| NOAA observations | 60 seconds |
| NASA imagery | 300 seconds |
| Risk evaluation | On new relevant observations |
| Simulated telemetry | 2 seconds |
| WebSocket updates | On state change or telemetry interval |

Intervals shall be configurable and adjusted according to source update frequency and usage restrictions.

## 10.4 Error Handling

The backend shall handle:

- Network timeouts.
- Invalid external responses.
- Missing observations.
- Corrupted image files.
- Unsupported image formats.
- Model loading failures.
- Inference errors.
- Database failures.
- Invalid state transitions.
- WebSocket disconnections.

The application shall never silently replace failed scientific observations with fabricated live values.

---

# 11. Artificial Intelligence Requirements

## 11.1 Reference Model Assets

The original repository identifies the following assets:

- continuum_cnn1.h5
- magnetogram_cnn1.h5
- cnn_1.ipynb
- interface.ipynb

Codex shall inspect the actual repository contents before implementation.

## 11.2 Model Integration

For each model, the system shall determine:

- Model architecture.
- Input tensor shape.
- Required image resolution.
- Number of input channels.
- Pixel normalisation requirements.
- Output tensor shape.
- Activation function.
- Class mapping.
- TensorFlow/Keras compatibility.

Models shall be loaded once during backend startup and reused for subsequent inference requests.

## 11.3 Dataset Requirements

The reference project reports using more than 20,000 solar images.

The actual dataset source, labels, usage permissions and preprocessing procedure must be verified before reuse.

If model retraining becomes necessary, the dataset shall include:

- Continuum images.
- Magnetogram images.
- Magnetic classification labels.
- Observation timestamps.
- Active region identifiers where available.

For actual solar flare forecasting research, additional time-aligned solar flare event labels shall be required.

## 11.4 Model Evaluation

Classification evaluation metrics:

- Accuracy.
- Precision.
- Recall.
- F1 score.
- Confusion matrix.
- Inference latency.

Forecasting evaluation, if implemented later:

- Forecast lead time.
- False alarm ratio.
- Probability of detection.
- True Skill Statistic.
- Heidke Skill Score.
- Probability calibration.

The original project reports 93% continuum classification accuracy and 91% magnetogram classification accuracy.

These figures shall be attributed to the original project and must not be presented as independently reproduced results without testing.

## 11.5 Model Validation Requirements

- Verify inference using known sample images.
- Verify class mapping.
- Verify preprocessing consistency.
- Detect invalid model outputs.
- Prevent unsupported probability claims.
- Record model version and source.
- Separate training and testing data by time or active region when retraining.
- Avoid data leakage from near-duplicate solar observations.

## 11.6 Model Availability Handling

If either model is unavailable:

- Display its unavailable status.
- Record the reason.
- Continue displaying available scientific observations.
- Generate only assessments supported by available evidence.
- Do not generate random or fabricated predictions.

---

# 12. External API Requirements

## 12.1 NASA Solar Dynamics Observatory

Official source:

https://sdo.gsfc.nasa.gov/

Required data:

| Data Type | Purpose |
|---|---|
| HMI Continuum | Optical solar image analysis |
| HMI Magnetogram | Magnetic field analysis |
| Observation Metadata | Source and timestamp validation |

Codex shall identify and verify the exact image retrieval endpoints from official sources and the reference repository.

NASA access requirements depend on the selected data service.

## 12.2 NOAA Space Weather Prediction Center

Base URL:

https://services.swpc.noaa.gov

Candidate endpoints:

| Endpoint | Purpose |
|---|---|
| /products/noaa-planetary-k-index.json | Planetary Kp observations |
| /products/solar-wind/plasma-1-day.json | Solar wind speed and density |
| /products/solar-wind/mag-1-day.json | Magnetic field observations |
| /products/alerts.json | Space weather alerts |
| /products/noaa-scales.json | NOAA scale information |
| /json/goes/ | GOES data directory |

GOES X-ray and proton flux endpoints shall be discovered from the official data directory.

All candidate endpoints and response schemas must be verified during development.

## 12.3 External API Reliability

The system shall implement:

- Configurable timeouts.
- Limited retries with exponential backoff.
- Response schema validation.
- Cached last-successful observations.
- Source health tracking.
- Observation freshness tracking.
- Graceful degradation.
- Source attribution.

---

# 13. Internal REST API Specification

Base URL:

http://localhost:8000/api

## 13.1 System APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Backend health |
| GET | /system/status | Overall service status |
| GET | /models/status | Model availability |

## 13.2 Solar APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /solar/continuum | Latest continuum image metadata |
| GET | /solar/magnetogram | Latest magnetogram image metadata |
| POST | /solar/refresh | Refresh solar observations |
| GET | /solar/history | Historical image observations |

## 13.3 Space Weather APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /weather/current | Latest observations |
| GET | /weather/history | Historical observations |
| GET | /weather/alerts | NOAA alerts |
| POST | /weather/refresh | Refresh observations |

## 13.4 AI Prediction APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | /predict/continuum | Continuum inference |
| POST | /predict/magnetogram | Magnetogram inference |
| POST | /predict/combined | Combined inference |
| GET | /predict/history | Prediction history |

Prediction endpoints shall accept multipart image uploads or validated references to cached observations.

## 13.5 Risk Assessment APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /risk/current | Latest risk assessment |
| GET | /risk/history | Risk assessment history |
| POST | /risk/evaluate | Recalculate experimental risk |

## 13.6 Satellite APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /satellite/status | Current simulated state |
| GET | /satellite/telemetry | Simulated telemetry |
| POST | /satellite/command | Execute simulation command |
| POST | /satellite/auto-mode | Configure automatic mode |
| POST | /satellite/reset | Reset simulated satellite |

## 13.7 Event APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /events | Retrieve mission events |
| GET | /events/export | Export event records |

## 13.8 Simulation APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /simulation/scenarios | Available scenarios |
| POST | /simulation/start | Start scenario |
| POST | /simulation/pause | Pause scenario |
| POST | /simulation/resume | Resume scenario |
| POST | /simulation/reset | Reset scenario |

## 13.9 Settings APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | /settings | Retrieve configuration |
| PUT | /settings | Update configuration |

## 13.10 WebSocket Interface

Endpoint:

ws://localhost:8000/ws/mission

Supported event types:

- weather_update
- solar_image_update
- prediction_update
- risk_update
- satellite_state_update
- telemetry_update
- mission_alert
- source_status_update

Each message shall include an event type, timestamp, data mode and payload.

## 13.11 Example AI Prediction Response

```json
{
  "model": "continuum_cnn",
  "predicted_class": "Beta",
  "output_score": 0.91,
  "score_type": "classification_score",
  "model_version": "reference-v1",
  "inference_time_ms": 240,
  "data_mode": "LIVE",
  "status": "success"
}
```

The above values are illustrative API examples, not actual inference results.

## 13.12 Example Risk Assessment Response

```json
{
  "risk_level": "HIGH",
  "experimental_score": 68,
  "hazard_type": "geomagnetic",
  "recommended_mode": "PROTECTION",
  "assessment_complete": true,
  "data_mode": "SIMULATION",
  "explanation": "Elevated environmental indicators in the selected scenario."
}
```

## 13.13 Example Satellite Command

Request:

```json
{
  "command": "ENTER_SAFE_MODE",
  "execution_type": "MANUAL",
  "target": "VIRTUAL_SATELLITE"
}
```

Response:

```json
{
  "success": true,
  "previous_mode": "NORMAL",
  "current_mode": "SAFE_MODE",
  "simulated": true
}
```

## 13.14 HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Record created |
| 400 | Invalid operation |
| 404 | Resource unavailable |
| 409 | Invalid state transition |
| 422 | Input validation failure |
| 429 | Request limit exceeded |
| 500 | Internal server error |
| 503 | Required service unavailable |

---

# 14. Database Requirements

## 14.1 Database Selection

SQLite shall be used for the MVP because it requires minimal configuration and supports local development.

SQLAlchemy shall provide database abstraction.

The architecture should allow migration to PostgreSQL in a future version.

## 14.2 Table: solar_observations

Stores solar image metadata.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| image_type | VARCHAR | Not null |
| image_path | TEXT | Not null |
| source_url | TEXT | Not null |
| observed_at | DATETIME | Nullable if unknown |
| fetched_at | DATETIME | Not null |
| checksum | VARCHAR | Indexed |
| data_mode | VARCHAR | Not null |
| validation_status | VARCHAR | Not null |

## 14.3 Table: weather_observations

Stores numerical space weather observations.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| metric_name | VARCHAR | Not null |
| value | FLOAT | Not null |
| unit | VARCHAR | Not null |
| source | VARCHAR | Not null |
| observed_at | DATETIME | Indexed |
| fetched_at | DATETIME | Not null |
| data_mode | VARCHAR | Not null |

## 14.4 Table: predictions

Stores AI inference results.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| observation_id | INTEGER | Foreign key |
| model_name | VARCHAR | Not null |
| model_version | VARCHAR | Not null |
| predicted_class | VARCHAR | Nullable |
| output_score | FLOAT | Nullable |
| inference_time_ms | FLOAT | Nullable |
| status | VARCHAR | Not null |
| error_message | TEXT | Nullable |
| data_mode | VARCHAR | Not null |
| created_at | DATETIME | Indexed |

## 14.5 Table: risk_assessments

Stores experimental risk assessment results.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| risk_level | VARCHAR | Not null |
| experimental_score | FLOAT | Nullable |
| hazard_type | VARCHAR | Not null |
| explanation | TEXT | Not null |
| evidence_json | JSON | Not null |
| recommended_mode | VARCHAR | Not null |
| assessment_complete | BOOLEAN | Not null |
| rule_version | VARCHAR | Not null |
| data_mode | VARCHAR | Not null |
| created_at | DATETIME | Indexed |

## 14.6 Table: satellite_profiles

Stores satellite simulation configurations.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| name | VARCHAR | Not null |
| orbit_type | VARCHAR | Not null |
| nominal_altitude_km | FLOAT | Nullable |
| payload_type | VARCHAR | Nullable |
| configuration_json | JSON | Not null |
| created_at | DATETIME | Not null |

## 14.7 Table: satellite_states

Stores simulated satellite telemetry and operating modes.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| satellite_id | INTEGER | Foreign key |
| risk_assessment_id | INTEGER | Foreign key, nullable |
| operating_mode | VARCHAR | Not null |
| battery_percentage | FLOAT | Not null |
| temperature | FLOAT | Not null |
| power_consumption | FLOAT | Not null |
| payload_status | VARCHAR | Not null |
| communication_status | VARCHAR | Not null |
| solar_panel_status | VARCHAR | Not null |
| auto_mode | BOOLEAN | Not null |
| data_mode | VARCHAR | Not null |
| created_at | DATETIME | Indexed |

## 14.8 Table: mission_events

Stores operational events.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| satellite_id | INTEGER | Foreign key, nullable |
| risk_assessment_id | INTEGER | Foreign key, nullable |
| event_type | VARCHAR | Not null |
| severity | VARCHAR | Not null |
| description | TEXT | Not null |
| previous_state | VARCHAR | Nullable |
| new_state | VARCHAR | Nullable |
| execution_type | VARCHAR | Not null |
| data_mode | VARCHAR | Not null |
| created_at | DATETIME | Indexed |

## 14.9 Table: simulation_runs

Stores simulation sessions.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| scenario_name | VARCHAR | Not null |
| scenario_type | VARCHAR | Not null |
| playback_speed | FLOAT | Not null |
| status | VARCHAR | Not null |
| started_at | DATETIME | Not null |
| completed_at | DATETIME | Nullable |

## 14.10 Table: settings

Stores application configuration.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| setting_key | VARCHAR | Unique |
| setting_value | JSON | Not null |
| updated_at | DATETIME | Not null |

## 14.11 Table: source_health

Stores external service availability.

| Column | Type | Constraint |
|---|---|---|
| id | INTEGER | Primary key |
| source_name | VARCHAR | Unique |
| status | VARCHAR | Not null |
| last_success_at | DATETIME | Nullable |
| last_attempt_at | DATETIME | Not null |
| error_message | TEXT | Nullable |

## 14.12 Database Relationships

```text
solar_observations
       |
       | 1:N
       v
   predictions

satellite_profiles
       |
       | 1:N
       v
 satellite_states
       ^
       | N:1
 risk_assessments
       |
       | 1:N
       v
  mission_events

satellite_profiles
       |
       | 1:N
       v
  mission_events
```

Risk assessment evidence shall reference the relevant prediction and weather observation identifiers.

## 14.13 Database Integrity Requirements

- Enable foreign key enforcement.
- Store timestamps in UTC.
- Prevent duplicate scientific observations.
- Index frequently queried timestamps.
- Validate numerical ranges.
- Use transactions for state changes and event creation.
- Keep synthetic and live data logically separated.
- Support database backup and restoration.
- Avoid storing large image binaries directly in SQLite.

---

# 15. Satellite Simulation Requirements

## 15.1 3D Satellite Components

The virtual satellite shall contain:

- Central spacecraft body.
- Solar panel wings.
- Communication antenna.
- Payload modules.
- Status indicators.
- Earth representation.
- Space environment.

## 15.2 User Interactions

- Camera rotation.
- Zoom.
- Camera reset.
- Animation toggle.
- Component inspection.
- Operating mode visualisation.

## 15.3 Simulated Telemetry

| Parameter | Unit |
|---|---|
| Battery level | Percentage |
| Temperature | Celsius |
| Power consumption | Watts |
| Payload status | Operational state |
| Communication status | Operational state |
| Solar panel status | Deployment state |
| Satellite mode | Operating state |

All generated telemetry shall be explicitly labelled as simulated.

## 15.4 Simulation Logic

The backend shall maintain the authoritative simulation state.

The frontend shall visualise the state received from the backend.

Manual commands and automatic decisions shall use the same state-transition validation mechanism.

Synthetic scenarios shall run in an isolated simulation context and shall not modify actual scientific observations.

---

# 16. Non-Functional Requirements

## 16.1 Performance

| ID | Requirement |
|---|---|
| NFR-01 | Cached API responses should complete within 500 ms under normal local conditions |
| NFR-02 | CNN inference should target completion within 5 seconds per image on supported hardware |
| NFR-03 | Dashboard should target initial rendering within 3 seconds after local services are ready |
| NFR-04 | Satellite simulation should target smooth rendering at 30 FPS or higher |
| NFR-05 | Models shall not reload for every prediction |

These are proposed performance targets and must be measured during testing.

## 16.2 Reliability

- Recover gracefully from external API failures.
- Preserve the last valid observations.
- Prevent invalid state transitions.
- Detect stale scientific data.
- Maintain consistent event records.
- Reconnect WebSocket sessions where applicable.

## 16.3 Security

- Store credentials in environment variables.
- Validate all uploaded files.
- Restrict uploads to supported image formats.
- Enforce configurable upload size limits.
- Restrict CORS to approved origins.
- Validate API request payloads.
- Prevent path traversal.
- Avoid exposing internal exception details.
- Keep simulation commands isolated from real spacecraft systems.
- Bind development services to localhost by default.

## 16.4 Maintainability

- Modular architecture.
- Consistent naming conventions.
- Type hints in backend code.
- Reusable frontend components.
- Centralised configuration.
- Documented service interfaces.
- Version-controlled dependencies.

## 16.5 Usability

- Clear navigation.
- Readable scientific measurements.
- Consistent risk indicators.
- Responsive layouts.
- Explicit error messages.
- Accessible colour contrast.
- Data provenance and freshness indicators.

## 16.6 Scientific Integrity

- No fabricated live data.
- No fabricated model predictions.
- No unsupported accuracy claims.
- No conversion of CNN scores into artificial Kp measurements.
- No unsupported claims of radiation protection.
- Clear separation between observed data, AI classifications and simulation data.

---

# 17. Project Directory Structure

```text
FlareSight-AI/
|
|-- backend/
|   |-- app/
|   |   |-- main.py
|   |   |-- config.py
|   |   |-- database.py
|   |   |-- db_models.py
|   |   |-- schemas.py
|   |   |
|   |   |-- routes/
|   |   |   |-- solar.py
|   |   |   |-- weather.py
|   |   |   |-- prediction.py
|   |   |   |-- risk.py
|   |   |   |-- satellite.py
|   |   |   |-- events.py
|   |   |   |-- simulation.py
|   |   |   |-- settings.py
|   |   |
|   |   |-- services/
|   |   |   |-- nasa_service.py
|   |   |   |-- noaa_service.py
|   |   |   |-- preprocessing.py
|   |   |   |-- inference_service.py
|   |   |   |-- hazard_engine.py
|   |   |   |-- risk_engine.py
|   |   |   |-- satellite_engine.py
|   |   |   |-- telemetry_service.py
|   |   |   |-- simulation_engine.py
|   |   |   |-- event_service.py
|   |   |   |-- scheduler.py
|   |   |   |-- websocket_manager.py
|   |   |
|   |   |-- utils/
|   |
|   |-- models/
|   |-- data/
|   |   |-- cache/
|   |   |-- scenarios/
|   |-- tests/
|   |-- requirements.txt
|   |-- .env.example
|
|-- frontend/
|   |-- src/
|   |   |-- components/
|   |   |-- pages/
|   |   |-- layouts/
|   |   |-- services/
|   |   |-- hooks/
|   |   |-- simulation/
|   |   |-- App.jsx
|   |   |-- main.jsx
|   |-- public/
|   |-- package.json
|   |-- vite.config.js
|
|-- docs/
|   |-- SRS.md
|   |-- ARCHITECTURE.md
|   |-- API.md
|   |-- MODEL_CARD.md
|   |-- TEST_REPORT.md
|   |-- DEVELOPMENT_CHECKLIST.md
|
|-- scripts/
|-- AGENTS.md
|-- THIRD_PARTY_NOTICES.md
|-- README.md
|-- .gitignore
```

---

# 18. Environment Configuration

Example backend environment variables:

```env
APP_NAME=FlareSight AI
APP_ENV=development
HOST=127.0.0.1
PORT=8000

DATABASE_URL=sqlite:///./data/flaresight.db

NOAA_BASE_URL=https://services.swpc.noaa.gov

NASA_REFRESH_SECONDS=300
NOAA_REFRESH_SECONDS=60

API_TIMEOUT_SECONDS=15
API_MAX_RETRIES=2

CONTINUUM_MODEL_PATH=./models/continuum_cnn1.h5
MAGNETOGRAM_MODEL_PATH=./models/magnetogram_cnn1.h5

FRONTEND_ORIGIN=http://localhost:5173

SIMULATION_ONLY=true
AUTO_MODE=true
```

Example frontend environment variables:

```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_URL=ws://localhost:8000/ws/mission
```

Any additional NASA credentials shall be configured only if required by the selected verified data service.

---

# 19. Testing Requirements

## 19.1 Unit Testing

- NASA response validation.
- NOAA response parsing.
- Image preprocessing.
- Model input validation.
- Model output interpretation.
- Hazard assessment.
- Risk score calculation.
- State transition validation.
- Recovery logic.
- Database operations.

## 19.2 Integration Testing

- NASA service to preprocessing.
- Preprocessing to CNN inference.
- NOAA service to hazard assessment.
- Risk assessment to decision engine.
- Decision engine to satellite simulator.
- Backend to database.
- Frontend to REST API.
- Frontend to WebSocket.

## 19.3 Test Cases

| ID | Test Scenario | Expected Result |
|---|---|---|
| TC-01 | Valid continuum image | Genuine classification result |
| TC-02 | Valid magnetogram image | Genuine classification result |
| TC-03 | Corrupted image upload | Validation error |
| TC-04 | Missing model file | Model unavailable status |
| TC-05 | NASA API unavailable | Cached image or unavailable state |
| TC-06 | NOAA API unavailable | Cached observations with freshness warning |
| TC-07 | Invalid NOAA response | Invalid data rejected |
| TC-08 | Quiet simulation scenario | NORMAL mode |
| TC-09 | Moderate simulation scenario | CAUTION mode |
| TC-10 | High-risk simulation scenario | PROTECTION mode |
| TC-11 | Critical simulation scenario | SAFE_MODE |
| TC-12 | Sustained recovery conditions | RECOVERY followed by NORMAL |
| TC-13 | Repeated threshold fluctuations | No uncontrolled state switching |
| TC-14 | Manual override | Valid simulated command executed |
| TC-15 | Missing critical observations | Incomplete or unavailable assessment |
| TC-16 | Model disagreement | Disagreement indicator displayed |
| TC-17 | Mission event generated | Database record created |
| TC-18 | WebSocket disconnection | Reconnection or visible fallback |
| TC-19 | Synthetic scenario execution | Live observations remain unchanged |
| TC-20 | Frontend production build | Build completes successfully |

Actual execution results shall be documented in TEST_REPORT.md.

---

# 20. Development Roadmap

## Phase 1 — Repository Analysis

- Inspect reference repository.
- Review notebooks.
- Verify model assets.
- Inspect model architecture.
- Identify preprocessing requirements.
- Verify reuse permissions.
- Identify dependency compatibility.

## Phase 2 — Project Initialisation

- Create project directory.
- Initialise FastAPI.
- Initialise React and Vite.
- Configure Python virtual environment.
- Configure database.
- Install compatible dependencies.

## Phase 3 — External Data Integration

- Implement NASA image service.
- Implement NOAA service.
- Validate actual responses.
- Implement caching.
- Implement source health monitoring.

## Phase 4 — AI Integration

- Integrate permitted pretrained models.
- Implement preprocessing.
- Execute genuine inference.
- Verify class mappings.
- Record model metadata.

## Phase 5 — Risk and Decision Engine

- Implement hazard assessment.
- Implement experimental risk scoring.
- Implement satellite state machine.
- Implement automatic decisions.
- Implement event logging.

## Phase 6 — Frontend Development

- Build mission dashboard.
- Build solar intelligence page.
- Build analytics page.
- Build satellite control centre.
- Build alerts page.

## Phase 7 — Satellite Simulation

- Build procedural 3D satellite.
- Implement simulated telemetry.
- Connect satellite states to frontend.
- Implement protective response visualisations.

## Phase 8 — Demonstration Mode

- Create synthetic scenarios.
- Implement scenario playback.
- Validate state transitions.
- Ensure isolation from live data.

## Phase 9 — Testing and Documentation

- Execute unit tests.
- Execute integration tests.
- Verify frontend build.
- Fix identified errors.
- Complete README and technical documentation.

---

# 21. MVP Development Schedule

| Phase | Estimated Duration |
|---|---|
| Repository analysis and setup | 30–60 minutes |
| NASA and NOAA integration | 45–90 minutes |
| AI model integration | 1–2 hours |
| Risk and decision engine | 1–2 hours |
| Frontend development | 1–2 hours |
| Satellite simulation | 1–2 hours |
| Testing and documentation | 1–2 hours |

Estimated total: approximately 6–12.5 hours.

The estimate assumes compatible and permitted model assets are available. Model retraining, dependency conflicts or unavailable scientific data may extend the schedule.

---

# 22. Risks and Mitigation

| Risk | Impact | Mitigation |
|---|---|---|
| Model incompatibility | Inference failure | Inspect and pin compatible dependencies |
| Missing reuse permission | Model or code reuse blocked | Obtain permission or independently implement replacements |
| External API failure | Missing observations | Cache valid data and display availability status |
| Incorrect preprocessing | Invalid classification | Reproduce and verify original preprocessing |
| Unvalidated risk scoring | Misleading scientific claims | Label scoring as experimental |
| False alarms | Unnecessary simulated responses | Use hysteresis and transparent rules |
| Limited development time | Incomplete functionality | Prioritise P0 requirements |
| GPU unavailable | Slow model training | Prefer pretrained inference |
| 3D performance issues | Poor user experience | Use lightweight procedural geometry |
| Model disagreement | Uncertain assessment | Display disagreement and reduce unsupported conclusions |
| Stale observations | Incorrect situational awareness | Enforce freshness checks |

---

# 23. Acceptance Criteria

The MVP shall be considered functionally complete when:

1. The backend starts successfully.
2. The frontend starts successfully.
3. NASA solar imagery is retrieved when available.
4. NOAA observations are retrieved when available.
5. Both permitted CNN models execute genuine inference.
6. Model results are stored in the database.
7. Experimental hazard and risk assessments are generated.
8. Risk assessment explanations are displayed.
9. The satellite simulation changes operating modes automatically.
10. Manual simulation commands work.
11. The 3D satellite reflects the current simulated state.
12. Mission events are recorded.
13. Data availability and freshness are displayed.
14. Synthetic scenarios execute independently of live observations.
15. API failures are handled gracefully.
16. Major interface controls are functional.
17. Automated tests are executed.
18. The frontend production build succeeds.
19. Installation and execution instructions are complete.
20. Original project attribution and scientific limitations are documented.

Unavailable model assets shall be reported as unresolved blockers rather than treated as successful completion.

---

# 24. Future Enhancements

- Validated time-series solar flare forecasting.
- CME detection and arrival-time estimation.
- Solar energetic particle forecasting.
- Orbit-specific satellite vulnerability modelling.
- Multi-satellite fleet monitoring.
- Physics-informed machine learning.
- Calibrated probabilistic forecasts.
- Advanced model explainability.
- Historical event benchmarking.
- Cloud deployment.
- PostgreSQL migration.
- Hardware-in-the-loop simulation.
- Arduino or ESP32-based satellite demonstration.
- CubeSat research integration subject to engineering validation.

---

# 25. References

1. Original FlareSight AI repository:  
   https://github.com/adakilinc/FlareSight-AI

2. NASA Solar Dynamics Observatory:  
   https://sdo.gsfc.nasa.gov/

3. NOAA Space Weather Prediction Center:  
   https://www.spaceweather.gov/

4. NOAA Space Weather Data Services:  
   https://services.swpc.noaa.gov/

5. NOAA GOES Data Directory:  
   https://services.swpc.noaa.gov/json/goes/

6. TensorFlow Documentation:  
   https://www.tensorflow.org/

7. FastAPI Documentation:  
   https://fastapi.tiangolo.com/

8. Three.js Documentation:  
   https://threejs.org/docs/

9. React Documentation:  
   https://react.dev/

---

# 26. Codex Development Instructions

Codex shall treat this SRS as the primary source of project requirements.

Before implementation:

- Read the entire SRS.
- Inspect the existing workspace.
- Inspect the reference repository.
- Verify source code and model reuse permissions.
- Identify technical blockers.
- Create AGENTS.md.
- Create a development checklist.

During implementation:

- Follow the defined architecture.
- Implement P0 requirements first.
- Create actual project files.
- Install compatible dependencies.
- Execute the application.
- Inspect and resolve errors.
- Validate scientific data sources.
- Execute genuine model inference.
- Connect frontend components to backend services.
- Maintain a development checklist.
- Preserve working functionality.
- Avoid unnecessary architectural complexity.
- Do not leave core functionality as placeholders.
- Do not fabricate scientific observations or model results.

After implementation:

- Execute all available tests.
- Verify the frontend production build.
- Generate a testing report.
- Document unresolved blockers.
- Document scientific limitations.
- Provide exact Windows PowerShell startup commands.
- Provide original project attribution.
- Report which requirements are completed, partially completed or incomplete.

The development priority shall be a working end-to-end pipeline:

**Scientific Data Acquisition → AI Inference → Hazard Assessment → Satellite Risk Assessment → Autonomous Decision → Satellite Simulation → Mission Dashboard**

---

**End of Software Requirements Specification**