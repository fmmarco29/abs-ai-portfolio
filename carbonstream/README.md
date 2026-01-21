# CarbonStream: Automated Emission Compliance

## Overview
CarbonStream is an NLP-driven solution designed to automate the extraction, validation, and reporting of vessel emissions data. As international regulations like the IMO Data Collection System (DCS) and EU Monitoring, Reporting, and Verification (MRV) become more stringent, the burden of data processing on shipowners and classification societies grows exponentially.

## Solution Architecture
1. **Document Parsing:** Using specialized NLP models (Fine-tuned BERT) to extract fuel consumption, transport work, and engine telemetry from unstructured noon reports and bunker delivery notes.
2. **Regulatory Validation Engine:** Cross-referencing extracted data against IMO/EU thresholds to detect anomalies or potential non-compliance before the final report is submitted.
3. **Automated Verification:** A pre-verification module that prepares files for ABS surveyors, reducing manual data entry and verification time by over 70%.

## Technical Highlights
- **Specialized Vocabulary:** Trained on maritime-specific lexicons (e.g., MGO, VLSFO, auxiliary boiler consumption patterns).
- **Temporal Consistency Checks:** Identifying logical gaps in reporting (e.g., impossible speed-to-consumption ratios).

## Tech Stack
- **Framework:** HuggingFace Transformers
- **API:** FastAPI for real-time reporting ingestion
- **Database:** PostgreSQL for structured compliance history

---
*Driving the global maritime fleet toward a transparent and decarbonized future.*
