# VisionHull: Automated Defect Recognition (ADR)

## Overview
VisionHull is a computer vision pipeline developed to automate the inspection of vessel hulls and offshore structures. By integrating high-resolution photography and drone footage with state-of-the-art object detection and segmentation models, VisionHull identifies structural anomalies that could compromise safety and environmental protection.

## Technical Challenge: The "Sea of Noise"
Inspecting a hull is difficult due to:
1. **Marine Growth:** Distinguishing between simple biofouling and critical corrosion.
2. **Lighting Conditions:** Harsh shadows or low-visibility underwater environments.
3. **Scale:** Inspecting thousands of square meters of steel with millimetric precision.

## The Solution
A multi-stage vision pipeline:
1. **Detection (YOLOv10):** Rapidly scans footage to locate potential defects (cracks, pitting, coating failure).
2. **Segmentation (SAM - Segment Anything Model):** Precisely masks the area of the defect to calculate its surface area and severity.
3. **Classification:** Categorizes defects based on the **ABS Guide for Nondestructive Inspection of Hull Welds**.

## Strategic Impact
Automating initial defect recognition allows ABS surveyors to focus their expertise on high-risk areas, significantly reducing the "time-in-dock" for vessels and increasing the frequency of structural health assessments.

## Tech Stack
- **Models:** YOLOv10, SAM (Segment Anything Model)
- **Programming:** Python, OpenCV, PyTorch
- **Platform:** Designed for integration with Edge AI devices on inspection drones.

---
*Ensuring the integrity of the global fleet through computer vision excellence.*
