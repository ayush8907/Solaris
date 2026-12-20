# FlareSight active-region models

Two independently trained CNNs classify active-region morphology. The upstream project weights are excluded. Neither model estimates flare probability, severity, arrival time or spacecraft risk. An Alpha region may flare. The advisory names are experimental interface rules only.

## Inputs and provenance

Supply paired continuum and line-of-sight magnetogram PNG or JPEG close-ups of the same region at similar times. Use the SolarMonitor HMI plot format where possible. The operator must check pairing. A single ordinary solar photograph, a full disk or a UV flare photo cannot substitute. Valid-looking unrelated images and other magnetic classes can still receive confident predictions.

The collectors sample every six days and match NOAA/USAF Solar Region Summary labels to daily SDO/HMI images by NOAA region and date. Views are not synchronized. Only exact Alpha and Beta reports are used. Selection, archive availability, evolving regions and temporal label mismatch can bias results. See backend/training/manifest.json and evaluation_manifest.json for individual URLs and reports. The eight examples are the first two internal test pairs per decision, selected to illustrate outcomes.

## Method

SolarMonitor plot crops remove printed annotations. Images are normalized to 80 by 48. Three convolution and pooling stages feed a linear classifier with pooled activations and image statistics including signal spread and polarity structure. The continuum view only indirectly suggests magnetic structure. PyTorch training used seed 37, AdamW and validation loss for epoch selection. Inference uses NumPy with numeric NPZ weights. Scores are uncalibrated.

A region-number hash grouped 425 pairs from 391 regions in 2023–24 into 314 training, 38 validation and 73 development test pairs. Both models got 47/73 correct. Model revisions used this comparison, so use the independent results below.

## Independent evaluation

Frozen sample of 81 distinct 2025 regions available at evaluation time, excluding development region numbers. Ground truth comprises 26 Alpha and 55 Beta. Always picking Beta gets 67.9% accuracy and 50% balanced accuracy.

| Input | Correct Alpha | Correct Beta | Accuracy | Balanced accuracy |
|---|---:|---:|---:|---:|
| Continuum |19/26|29/55|59.3%|62.9%|
| Magnetogram |21/26|28/55|60.5%|65.8%|

The 70% cutoff is a design choice. Either score below it withheld a decision in 65 cases. Two disagreements gave caution. Nine paired Beta predictions matched the reference. Only three of five paired Alpha predictions matched. These small subsets do not validate protection decisions. See backend/models/evaluation_2025.json for individual outputs.

## Reproduction

From backend, use a separate Python environment with torch 2.6 CPU, numpy 2.4.6, Pillow 13 and httpx. Download each manifest entry's two URLs as ID_continuum.png and ID_magnetogram.png beside ID.json containing the entry. Use separate directories for the two manifests. Run python training/train.py TRAIN_DIRECTORY then python training/evaluate.py EVALUATION_DIRECTORY in a copy of the project, as this replaces model artifacts. For new data use python training/collect.py DIRECTORY YEAR. Archive availability varies.
