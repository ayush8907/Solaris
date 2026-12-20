# Solaris

Solaris (formerly FlareSight AI) is a research prototype for satellite mission teams. Two local CNNs classify paired solar images. The app logs a review advisory. It cannot predict a flare or command spacecraft hardware.

[Pitch deck with animation](Solaris.pptx) · [Model validation](docs/MODEL_CARD.md) · [Classifier preview](Classifier-Preview.png)

## Image Classifier

Open [the classifier](http://127.0.0.1:8002/#classify). Select archived region 13411 or 13179, or upload two matched active-region close-ups. Click **Classify both images**. No timestamp or network connection is needed for inference. This feature runs independently of Mission Control and Solar Intelligence.


Local research simulator for Windows. Start in [Mission Control](http://127.0.0.1:8002/). Use Simulation → Satellite recovery → Start to see protective action and recovery. Return to observations restores the independent observation-driven satellite. Manual commands turn off automatic control until re-enabled. Settings affect both contexts. Only one operator and one backend process are supported.

## Local setup

Open PowerShell at the repository root with Python 3.11 and Node 24 installed. Build the frontend, then start the backend.

~~~powershell
Set-Location frontend
npm.cmd ci
npm.cmd test
npm.cmd run build
Set-Location ..\backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
$env:DATA_DIR='data/classifier'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8002
~~~

For frontend development run npm.cmd run dev from frontend in a second terminal and open http://127.0.0.1:5173. Production needs only the Python server. Outbound HTTPS is required for observations. Offline, use Simulation. Cached measurements are labeled and excluded after failed retrieval. Stop the backend before backing up or restoring the entire backend/data folder.

## Limits

No real spacecraft interface. The new region classifiers have limited accuracy. Weather scores and satellite simulations remain separate. See [model card](docs/MODEL_CARD.md), [architecture](docs/ARCHITECTURE.md), [API](docs/API.md), [tests](docs/TEST_REPORT.md), [requirements status](docs/DEVELOPMENT_CHECKLIST.md) and [attribution](THIRD_PARTY_NOTICES.md).
## Solar Intelligence

The server checks NOAA's GOES SUVI 131 Å directory and seven-day X-ray flare catalog every minute plus network time. Observations can lag. Save an original PNG and upload it unchanged for automatic SHA-256 matching against up to 360 images collected since startup. Other images require a supplied UTC time. Matching compares that time with stored observations at or before capture, with maximum ages of 6 h for Kp, 15 min for proton flux and 10 min for other metrics. The timestamp is the frame end. Scores reflect the weather at that time under current sensitivity settings. They do not infer risk from pixels. The flare catalog has limited coverage. No match does not rule out a flare.


