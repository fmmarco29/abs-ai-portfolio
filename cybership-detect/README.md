# CYBERSHIP-DETECT: AI-Driven ICS Security

## Overview
As the maritime industry migrates toward "Smart Ships" and Autonomous Surface Vessels (MAS), the attack surface for cybersecurity threats grows. CyberShip-Detect is an anomaly detection system designed specifically for the industrial control systems (ICS) and SCADA networks that manage a vessel's propulsion, power, and ballast systems.

## The Challenge: Maritime OT Security
Vessel Operational Technology (OT) differs from IT:
1. **Low Latency Reqs:** Security layers cannot interfere with critical engine commands.
2. **Deterministic Traffic:** Shipboard networks are typically highly predictable, making anomalies easier to spot if the baseline is correct.
3. **Legacy Systems:** Older vessels lack modern encrypted protocols.

## The Solution
1. **Unsupervised Anomaly Detection:** Using Isolation Forests and LSTM-based Autoencoders to baseline "Normal Operational State" for engine and PLC traffic.
2. **Context-Aware Alerts:** The system distinguishes between "High Load" (normal during heavy sea state) and "Malicious Instruction Injection."
3. **ABS Guide Compliance:** Integrated with the **ABS Guide for Cybersecurity Events Management**.

## Tech Stack
- **Library:** Scikit-learn, PyTorch
- **Data Capture:** PCAP analysis and Modbus/TCP protocol parsing.
- **Monitoring:** ELK Stack (Elasticsearch, Logstash, Kibana) dashboard for chief engineers.

---
*Securing the critical infrastructure of the global maritime supply chain.*
