<div align="center">

# OsteoCare AI

### AI-Assisted Early Detection and Monitoring System for Osteoarthritis

*Screening support and movement monitoring for knee osteoarthritis, combining AI, IoT sensing and clinical data.*

<br>

<img src="https://img.shields.io/badge/Smart_India_Hackathon-2026-00D9FF?style=for-the-badge&labelColor=050B14" alt="Smart India Hackathon 2026">
<img src="https://img.shields.io/badge/Problem_Statement-SIH26004-00C9A7?style=for-the-badge&labelColor=050B14" alt="Problem Statement SIH26004">
<img src="https://img.shields.io/badge/Domain-AI_%2B_IoT_%2B_Healthcare-0A84FF?style=for-the-badge&labelColor=050B14" alt="Domain: AI, IoT and Healthcare">
<br>
<img src="https://img.shields.io/badge/Stage-Hackathon_Prototype-102A43?style=flat-square&labelColor=050B14&color=00D9FF" alt="Stage: hackathon prototype">
<img src="https://img.shields.io/badge/Use-Screening_Support_Only-E5484D?style=flat-square&labelColor=050B14" alt="Screening support only, not a diagnosis">
<img src="https://img.shields.io/badge/License-To_Be_Added-8FA6BC?style=flat-square&labelColor=050B14" alt="License to be added">
<img src="https://img.shields.io/badge/Docs-In_Progress-00C9A7?style=flat-square&labelColor=050B14" alt="Documentation in progress">

<br><br>

**Candidate technology stack** *(see [Software Technology Stack](#software-technology-stack) for what is verified)*

<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
<img src="https://img.shields.io/badge/Flutter-02569B?style=flat-square&logo=flutter&logoColor=white" alt="Flutter">
<img src="https://img.shields.io/badge/TensorFlow-FF6F00?style=flat-square&logo=tensorflow&logoColor=white" alt="TensorFlow">
<img src="https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white" alt="PyTorch">
<img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white" alt="OpenCV">
<img src="https://img.shields.io/badge/MediaPipe-0097A7?style=flat-square&logo=google&logoColor=white" alt="MediaPipe">
<img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn">
<img src="https://img.shields.io/badge/ESP32-E7352C?style=flat-square&logo=espressif&logoColor=white" alt="ESP32">
<img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
<img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
<img src="https://img.shields.io/badge/Three.js-000000?style=flat-square&logo=threedotjs&logoColor=white" alt="Three.js">
<img src="https://img.shields.io/badge/Bootstrap-7952B3?style=flat-square&logo=bootstrap&logoColor=white" alt="Bootstrap">

<br><br>

**Demo:** `[ADD DEMO URL]` &nbsp;|&nbsp; **Documentation:** `[ADD DOCS LINK]` &nbsp;|&nbsp; **Contributing:** [Guidelines](#contributing) &nbsp;|&nbsp; **Issues:** `[ADD ISSUES URL]`

</div>

<!--
  OPTIONAL: enable these after the repository is public and OWNER/REPO are set.
  <img src="https://img.shields.io/github/stars/OWNER/REPO?style=flat-square&labelColor=050B14&color=00D9FF" alt="Stars">
  <img src="https://img.shields.io/github/forks/OWNER/REPO?style=flat-square&labelColor=050B14&color=00C9A7" alt="Forks">
  <img src="https://img.shields.io/github/last-commit/OWNER/REPO?style=flat-square&labelColor=050B14&color=0A84FF" alt="Last commit">
  <img src="https://github-readme-stats.vercel.app/api/pin/?username=OWNER&repo=REPO&theme=radical" alt="Repository card">
-->

> [!IMPORTANT]
> **OsteoCare AI is a screening and monitoring support system. It is not a medical device, it does not provide a definitive diagnosis, and it does not replace a qualified doctor.** All outputs must be reviewed by a qualified healthcare professional.

> [!NOTE]
> **Documentation status.** This README was written as a documentation template **without access to the project repository**. Every feature, technology and test below is therefore marked **Planned** or **To be verified** by default. Before publishing, audit the repository and update each status honestly (see the [Pre-publication checklist](#pre-publication-checklist)). Text in `[SQUARE BRACKETS]` is a placeholder to fill in.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Problem Statement](#problem-statement)
3. [Project Objectives](#project-objectives)
4. [Key Features](#key-features)
5. [System Architecture](#system-architecture)
6. [Complete System Workflow](#complete-system-workflow)
7. [AI and Machine Learning Modules](#ai-and-machine-learning-modules)
8. [Dataset Documentation](#dataset-documentation)
9. [IoT Hardware Components](#iot-hardware-components)
10. [Software Technology Stack](#software-technology-stack)
11. [Website Modules and Pages](#website-modules-and-pages)
12. [Mobile Application Modules](#mobile-application-modules)
13. [Offline and Online Architecture](#offline-and-online-architecture)
14. [Data Privacy and Healthcare Safety](#data-privacy-and-healthcare-safety)
15. [Project Folder Structure](#project-folder-structure)
16. [Installation and Setup Guide](#installation-and-setup-guide)
17. [ESP32 Firmware Documentation](#esp32-firmware-documentation)
18. [API Documentation](#api-documentation)
19. [Model Training and Evaluation](#model-training-and-evaluation)
20. [Screenshots and Graphical Documentation](#screenshots-and-graphical-documentation)
21. [Testing and Validation](#testing-and-validation)
22. [Project Roadmap](#project-roadmap)
23. [Team and Contributions](#team-and-contributions)
24. [Future Scope](#future-scope)
25. [Challenges and Limitations](#challenges-and-limitations)
26. [Ethical Considerations](#ethical-considerations)
27. [Security](#security)
28. [Contributing](#contributing)
29. [Development Guidelines](#development-guidelines)
30. [License](#license)
31. [Acknowledgements](#acknowledgements)
32. [References](#references)
33. [Contact](#contact)
34. [Disclaimer](#disclaimer)
35. [Final Project Summary](#final-project-summary)

---

## Project Overview

**OsteoCare AI** is an AI-assisted healthcare screening and monitoring platform designed to support **early risk assessment and monitoring of knee osteoarthritis**. It brings several data sources into one workflow:

| # | Capability | Description |
|---|------------|-------------|
| 1 | Knee X-ray analysis | AI-assisted review of knee radiographs |
| 2 | Clinical risk assessment | Questionnaire and clinical-data-based risk estimation |
| 3 | IoT movement monitoring | Wearable ESP32 device with motion sensors |
| 4 | Knee angle and motion analysis | Thigh and shin IMUs for joint movement |
| 5 | Foot pressure analysis | Insole force sensors for load distribution |
| 6 | Camera-based gait analysis | Pose estimation from video |
| 7 | Patient history management | Longitudinal records per patient |
| 8 | AI-generated screening reports | Structured, shareable PDF output |
| 9 | Offline and online data management | Local-first storage with cloud synchronization |
| 10 | Website and mobile application | Dashboard for clinicians, app for field use |

### What is osteoarthritis?

Osteoarthritis (OA) is a long-term degenerative joint condition in which the cartilage cushioning the joint gradually wears down, accompanied by changes in the underlying bone and surrounding tissues. The **knee** is one of the most commonly affected joints. Typical symptoms include joint pain, stiffness (especially in the morning or after rest), reduced range of motion and difficulty with walking or climbing stairs. Commonly discussed risk factors include increasing age, higher body weight, previous joint injury and repetitive joint loading.

### Why early screening matters

OA progression cannot currently be reversed, but earlier identification gives patients and clinicians more room to act: lifestyle and weight management, exercise and physiotherapy, pain management and timely specialist referral. Screening in community or low-resource settings is difficult when specialist access, imaging and gait laboratories are limited.

### What problem this project addresses

Knee OA assessment typically depends on specialist consultation, radiography and subjective reporting. Objective, repeatable movement measurements are rarely available outside specialised laboratories. OsteoCare AI explores whether low-cost sensing, pose estimation and AI-assisted analysis can provide **structured, objective screening support** and **longitudinal monitoring**.

### How the system helps

- Collects structured clinical information in a consistent format.
- Captures objective knee-motion and foot-pressure data using a low-cost wearable prototype.
- Offers an optional camera-based gait view that needs no extra hardware.
- Provides AI-assisted analysis of knee X-rays as decision support.
- Stores patient history so changes can be tracked over time.
- Produces readable reports for review by a doctor.

### Who can use the platform

| User | Use |
|------|-----|
| Patients | Self-reported symptoms, movement sessions, personal history |
| Community health workers | Field screening with the mobile app, including offline use |
| Doctors and physiotherapists | Review of results, history and reports |
| Researchers and developers | Consented data collection and model development |

### What makes this project different

- **Multiple independent modalities** (imaging, clinical, wearable, camera) rather than a single input.
- **Low-cost, open hardware** prototype based on commodity components.
- **Offline-first design** suited to areas with unreliable connectivity.
- **Multilingual interface goals** (English, Hindi, Marathi).
- **Honest evidence handling:** separate models are kept separate and are not merged into a "multimodal" model without a valid matched dataset.

---

## Problem Statement

Knee osteoarthritis is a major cause of pain and reduced mobility, yet early signs are often missed.

**Current limitations**

- **Late detection.** Patients often seek care only once pain or disability is significant.
- **Limited specialist access.** Radiologists and orthopaedic specialists are concentrated in urban centres.
- **Subjective assessment.** Pain and function scores depend on patient recall and clinician judgement.
- **No objective movement data.** Gait laboratories are expensive and rarely available in primary care.
- **Fragmented records.** Imaging, questionnaires and follow-up data are rarely linked.
- **Connectivity gaps.** Cloud-only tools do not work reliably in remote settings.

**The need.** An integrated, affordable, offline-capable platform that combines clinical data, imaging and objective movement measurements to support early screening and monitoring, while keeping the clinician in the loop.

> Problem statement reference: **SIH26004** (Smart India Hackathon 2026). Organisation and theme: `[ADD ORGANIZATION / THEME]`. Paste the official problem statement text here after verifying it against the SIH portal.

---

## Project Objectives

**Healthcare objectives**

- Support earlier identification of people who may be at risk of knee OA.
- Provide objective, repeatable measurements to complement clinical assessment.
- Enable longitudinal monitoring of movement and symptoms.
- Reduce the barrier to screening in community and low-resource settings.
- Keep a qualified clinician in the decision loop at all times.

**Technical objectives**

- Build separate, well-evaluated AI/ML modules for X-ray, clinical, IoT and camera data.
- Design a low-cost wearable ESP32 prototype with two IMUs and four pressure sensors.
- Implement a hybrid offline/online architecture with safe synchronization.
- Deliver a web dashboard and a mobile application with PDF reporting.
- Document datasets, limitations and evaluation honestly and reproducibly.
- Apply privacy-by-design principles for health data.

---

## Key Features

**Status legend**

<img src="https://img.shields.io/badge/Implemented-00C9A7?style=flat-square&labelColor=050B14" alt="Implemented"> Verified working in the repository &nbsp;
<img src="https://img.shields.io/badge/In_Development-0A84FF?style=flat-square&labelColor=050B14" alt="In Development"> Partly built, not yet verified end-to-end &nbsp;
<img src="https://img.shields.io/badge/Planned-8FA6BC?style=flat-square&labelColor=050B14" alt="Planned"> Designed, not started

> All rows default to **Planned**. Change a status only after verifying it in the repository.

| Category | Feature | Status |
|----------|---------|--------|
| **AI/ML** | Independent models per data modality | Planned |
| | Result visualisation and confidence reporting | Planned |
| **X-ray analysis** | Knee X-ray upload, preprocessing and KL-grade estimation (0-4) | Planned |
| | Heatmap-style explanation of model focus | Planned |
| **Clinical assessment** | Structured questionnaire (age, BMI, pain, stiffness, function) | Planned |
| | ML-based clinical risk score | Planned |
| **IoT monitoring** | ESP32 wearable with BLE / Wi-Fi streaming | Planned |
| | Live sensor dashboard | Planned |
| **Knee movement analysis** | Knee flexion angle from thigh and shin IMUs | Planned |
| | Range of motion and cadence indicators | Planned |
| **Foot pressure analysis** | Four-zone insole pressure distribution | Planned |
| | Left/right comparison (requires both sides to be measured) | Planned |
| **Camera gait analysis** | MediaPipe Pose landmarks and 2D knee angle estimate | Planned |
| | Step counting and walking pattern summary | Planned |
| **Patient management** | Registration, anonymised ID / QR code, history | Planned |
| **Report generation** | PDF screening report | Planned |
| **Offline functionality** | Local SQLite storage, offline sessions, local reports | Planned |
| **Online synchronization** | Queue-based sync with duplicate prevention | Planned |
| **Multilingual support** | English, Hindi, Marathi | Planned |
| **Website dashboard** | Clinician and patient web interface | Planned |
| **Mobile application** | Flutter app with BLE, camera and offline mode | Planned |

---

## System Architecture

The architecture is organised in five layers: user, IoT, processing, output and storage.

```mermaid
flowchart TB
    subgraph L1["User Layer"]
        P(["Patient / Clinician"])
        APP["Website / Mobile App"]
    end

    subgraph L2["IoT Layer"]
        IMU["2 x MPU6050<br/>thigh and shin"]
        FSR["4 x FSR-402<br/>shoe insole"]
        ESP["ESP32 Device"]
    end

    subgraph L3["Processing Layer"]
        PD["Patient Data<br/>profile, consent, questionnaire"]
        SDP["Sensor Data Processing"]
        AIML["AI / ML Modules"]
        RISK["Risk Assessment"]
    end

    subgraph L4["Output Layer"]
        DASH["Results Dashboard"]
        PDF["PDF Report"]
    end

    subgraph L5["Storage Layer"]
        LOCAL[("Local Storage<br/>SQLite")]
        CLOUD[("Cloud Database<br/>PostgreSQL")]
    end

    P --> APP
    APP --> PD
    IMU --> ESP
    FSR --> ESP
    ESP -->|"BLE / Wi-Fi"| SDP
    PD --> AIML
    SDP --> AIML
    AIML --> RISK
    RISK --> DASH
    DASH --> PDF
    PDF --> LOCAL
    DASH --> LOCAL
    LOCAL -.->|"sync when online"| CLOUD

    classDef brand fill:#102A43,stroke:#00D9FF,color:#F5FAFF,stroke-width:1px
    classDef store fill:#091525,stroke:#00C9A7,color:#F5FAFF,stroke-width:1px
    class P,APP,IMU,FSR,ESP,PD,SDP,AIML,RISK,DASH,PDF brand
    class LOCAL,CLOUD store
```

### Offline and online data flow

```mermaid
flowchart LR
    subgraph OFFP["Offline path"]
        A1["App + ESP32"] --> A2["Local processing"]
        A2 --> A3[("SQLite")]
        A3 --> A4["Local PDF report"]
    end

    subgraph ONP["Online path"]
        B1["App / Website"] --> B2["FastAPI backend"]
        B2 --> B3[("PostgreSQL")]
        B3 --> B4["Dashboard and cloud reports"]
    end

    A3 -.->|"sync queue when connected"| B2

    classDef brand fill:#102A43,stroke:#00D9FF,color:#F5FAFF
    classDef store fill:#091525,stroke:#00C9A7,color:#F5FAFF
    class A1,A2,A4,B1,B2,B4 brand
    class A3,B3 store
```

### Component description

| Component | Responsibility |
|-----------|----------------|
| **Patient / Clinician** | Registers, gives consent, supplies information, reviews results. |
| **Website / Mobile App** | User interface for data entry, device connection, camera capture, results and reports. |
| **Patient Data** | Demographics (minimised), anonymised ID, consent record, questionnaire answers. |
| **ESP32 device** | Reads IMUs (I2C) and force sensors (ADC), timestamps samples and streams them over BLE or Wi-Fi. |
| **Sensor Data Processing** | Validation, calibration, filtering, segmentation and feature extraction. |
| **AI / ML Modules** | Independent models for X-ray, clinical, IoT and camera analysis. |
| **Risk Assessment** | Presents per-module outputs and a screening summary for clinician review. |
| **Results Dashboard** | Visualises outputs, trends and history. |
| **PDF Report** | Portable summary of a screening session. |
| **Local Storage (SQLite)** | Device-side records and sync queue; works without internet. |
| **Cloud Database (PostgreSQL)** | Central, access-controlled storage and backup. |

### Data flow

```mermaid
flowchart LR
    S["Raw signals<br/>IMU, FSR, video, X-ray, form"] --> V["Validation and<br/>quality checks"]
    V --> C["Calibration and<br/>cleaning"]
    C --> F["Feature extraction"]
    F --> M["Module inference"]
    M --> R["Results and<br/>explanations"]
    R --> O["Dashboard and<br/>PDF report"]
    R --> D[("Patient history")]

    classDef brand fill:#102A43,stroke:#00D9FF,color:#F5FAFF
    classDef store fill:#091525,stroke:#00C9A7,color:#F5FAFF
    class S,V,C,F,M,R,O brand
    class D store
```

---

## Complete System Workflow

```mermaid
flowchart TD
    START(["Start"]) --> REG["1. Patient registration"]
    REG --> CONSENT{"2. Consent given?"}
    CONSENT -->|"No"| STOP(["Stop: no data collected"])
    CONSENT -->|"Yes"| INFO["3. Patient information collection"]
    INFO --> QUEST["4. Clinical questionnaire"]
    QUEST --> DEV{"IoT device available?"}
    DEV -->|"Yes"| CONN["5. IoT device connection"]
    CONN --> SENS["6. Sensor data collection"]
    DEV -->|"No"| XQ
    SENS --> XQ{"Upload knee X-ray?"}
    XQ -->|"Yes"| XRAY["7. X-ray upload"]
    XQ -->|"No"| CQ
    XRAY --> CQ{"Run camera gait analysis?"}
    CQ -->|"Yes"| CAM["8. Camera gait analysis"]
    CQ -->|"No"| PRE
    CAM --> PRE["9. Data preprocessing"]
    PRE --> AI["10. AI model analysis<br/>(per module)"]
    AI --> RISK["11. Risk assessment"]
    RISK --> SHOW["12. Results display"]
    SHOW --> PDFR["13. PDF report generation"]
    PDFR --> STORE[("14. Patient history storage")]
    STORE --> ONLINE{"Internet available?"}
    ONLINE -->|"Yes"| SYNC["15. Cloud synchronization"]
    ONLINE -->|"No"| QUEUE["Keep in sync queue"]
    QUEUE -.->|"retry later"| ONLINE
    SYNC --> END(["End"])

    classDef step fill:#102A43,stroke:#00D9FF,color:#F5FAFF
    classDef decision fill:#091525,stroke:#00C9A7,color:#F5FAFF
    classDef term fill:#050B14,stroke:#8FA6BC,color:#F5FAFF
    class REG,INFO,QUEST,CONN,SENS,XRAY,CAM,PRE,AI,RISK,SHOW,PDFR,SYNC,QUEUE step
    class CONSENT,DEV,XQ,CQ,ONLINE decision
    class START,STOP,END,STORE term
```

---

## AI and Machine Learning Modules

OsteoCare AI uses **five independent modules**. Each module has its own input data, model and outputs. They are **not** fused into a single multimodal model, because that would require a valid, matched dataset (the same patients with X-ray, clinical, sensor and camera data and reliable labels) and a validated fusion method. Until such data exist, results are shown **side by side** for clinician interpretation.

```mermaid
flowchart LR
    subgraph INPUTS["Inputs"]
        I1["Knee X-ray"]
        I2["Clinical questionnaire"]
        I3["IMU signals"]
        I4["Foot pressure signals"]
        I5["Gait video"]
    end

    subgraph MODULES["Independent modules"]
        M1["Module 1<br/>X-ray CNN"]
        M2["Module 2<br/>Clinical ML"]
        M3["Module 3<br/>IMU analysis"]
        M4["Module 4<br/>Pressure analysis"]
        M5["Module 5<br/>Pose-based gait"]
    end

    AGG["Result aggregation<br/>side by side, no fused model"]
    REVIEW["Clinician review<br/>and report"]

    I1 --> M1 --> AGG
    I2 --> M2 --> AGG
    I3 --> M3 --> AGG
    I4 --> M4 --> AGG
    I5 --> M5 --> AGG
    AGG --> REVIEW

    classDef brand fill:#102A43,stroke:#00D9FF,color:#F5FAFF
    class I1,I2,I3,I4,I5,M1,M2,M3,M4,M5,AGG,REVIEW brand
```

### Module 1: Knee X-ray Analysis

| Aspect | Details |
|--------|---------|
| **Input** | Knee radiograph (anteroposterior view), uploaded as an image file. |
| **Processing** | Quality check, optional knee-region localisation or cropping, resizing to the model input size, intensity normalisation, optional contrast enhancement (e.g. CLAHE), augmentation during training only. |
| **Model options** | Custom CNN baseline, ResNet, EfficientNet (transfer learning). The final choice is decided by validation results. |
| **Output** | Estimated **Kellgren-Lawrence (KL) grade 0-4** with class probabilities, plus a visual explanation such as Grad-CAM. |
| **Evaluation** | Accuracy, per-class precision/recall/F1, confusion matrix, quadratic weighted kappa and mean absolute grade error (useful because KL grades are ordered). |
| **Limitations** | Depends on image quality and view; labels are subjective with inter-reader variability; models may not generalise across hospitals or X-ray machines; grading is a decision-support estimate only. |

KL grades, for reference: 0 no OA, 1 doubtful, 2 minimal, 3 moderate, 4 severe.

### Module 2: Clinical Risk Assessment

| Aspect | Details |
|--------|---------|
| **Input** | Age, BMI, pain score (e.g. 0-10), morning stiffness duration, walking difficulty, stair-climbing difficulty, previous injury history. Additional fields may be added when supported by data. |
| **Processing** | Validation, missing-value handling, encoding, scaling, feature selection. |
| **Algorithms** | Logistic Regression (interpretable baseline), Random Forest, XGBoost. |
| **Output** | Risk category or probability with feature-contribution explanation (e.g. coefficients or SHAP). |
| **Evaluation** | Accuracy, precision, recall, F1, ROC-AUC, calibration, patient-level split. |
| **Limitations** | Requires a labelled clinical dataset with consistent definitions; self-reported inputs are subjective; population-specific bias is likely; a risk score is not a diagnosis. |

### Module 3: IoT Movement Analysis

| Aspect | Details |
|--------|---------|
| **Input** | Accelerometer and gyroscope data from two MPU6050 sensors (thigh and shin). |
| **Processing** | Sensor calibration (gyro bias, accelerometer offsets), low-pass / band-pass filtering, orientation estimation (complementary or Madgwick-type filter), sensor-to-segment alignment in a neutral standing pose, gait-cycle segmentation. |
| **Outputs** | Knee flexion angle over time, range of motion, cadence, stride-time variability, movement symmetry indicators. |
| **Limitations** | Gyroscope drift; accuracy depends on strap placement and soft-tissue motion; one thigh-shin pair measures one leg at a time, so left/right symmetry needs two sessions or a second set of sensors; outputs are **descriptive movement indicators**, not an OA diagnosis, unless a labelled dataset supports a trained classifier. |

### Module 4: Foot Pressure Analysis

| Aspect | Details |
|--------|---------|
| **Input** | Four FSR-402 readings: heel, inner forefoot, outer forefoot, toe. |
| **Processing** | Baseline removal, smoothing, per-sensor normalisation, stance-phase detection, relative pressure distribution (percent per zone). |
| **Outputs** | Pressure distribution across the four zones, timing of loading, left/right comparison when both feet are measured. |
| **Limitations** | FSRs are sensitive to placement, bending, temperature, hysteresis and drift; readings are best treated as **relative** unless calibrated against known loads; four points give a coarse picture of plantar pressure. |

### Module 5: Camera-Based Gait Analysis

| Aspect | Details |
|--------|---------|
| **Input** | Short video of the patient walking, from a phone or webcam. |
| **Processing** | OpenCV frame handling, MediaPipe Pose landmark detection, smoothing, knee angle from hip-knee-ankle landmarks, step detection from ankle or heel vertical movement. |
| **Outputs** | Knee angle estimates, step count, cadence, a walking pattern summary. |
| **Limitations** | 2D video gives a projected angle that depends on camera position; lighting, clothing and occlusion affect landmarks; accuracy is not equal to laboratory motion capture; results must be validated against a reference before any claims are made. |

---

## Dataset Documentation

### Research data sources

> No dataset sizes, patient counts or model accuracies are stated here, because none have been verified for this project. Check each official page for current content, access process and licence terms.

| Dataset | Source | Data type | Intended purpose in OsteoCare AI | Availability / access conditions | Official link |
|---------|--------|-----------|----------------------------------|----------------------------------|---------------|
| **Osteoarthritis Initiative (OAI)** | NIH-funded multicentre longitudinal study | Clinical data, knee imaging (including radiographs) | Module 1 (X-ray) and Module 2 (clinical features) research | Controlled access through the NIMH Data Archive; registration and a data use agreement are required. Confirm which grade labels are included in each release. | https://nda.nih.gov/oai/ |
| **Multicenter Osteoarthritis Study (MOST)** | UCSF-led longitudinal cohort | Clinical and imaging data | Module 1 and 2 research | Data access follows the study's request process; terms apply. | https://mostonline.ucsf.edu/ |
| **CHECK study** | Cohort of people with early knee/hip symptoms | Clinical and imaging data | Module 2 research on early OA | Access by request; collaboration or approval conditions may apply. | https://www.check-research.com/ |
| **KNOAP 2020** | Grand Challenge | Challenge data for knee OA prediction | Reference for study design and benchmarking | Subject to the challenge's data terms; check the Data page. | https://knoap2020.grand-challenge.org/Data/ |
| **PhysioNet** | Physiological signal repository | Collections of physiological and gait-related signals | Reference signals for Module 3 and 4 pipeline development | Each collection has its own licence; some require credentialed access. Not specific to knee OA. | https://physionet.org/ |
| **UCI Machine Learning Repository** | Public ML repository | Tabular datasets, including human-activity datasets from wearable sensors | Prototyping Module 2 tabular methods and Module 3 signal processing | Per-dataset licence; generally open. Not knee-OA specific. | https://archive.ics.uci.edu/ |
| **KIMORE** | AImageLab, University of Modena and Reggio Emilia | Rehabilitation exercise motion data with clinical scores | Reference for movement-quality scoring ideas (Module 5) | Check the official page for access and terms. Not knee-OA specific. | https://aimagelab.unimore.it/imagelab/page.asp?IdPage=23 |
| **COCO** | COCO Consortium | General images with human keypoint annotations | Background for pose-estimation research; MediaPipe Pose is pre-trained, so COCO is not required to run the pipeline | Check the official terms for images and annotations. Not medical data. | https://cocodataset.org/ |

### Which source fits which module

| Module | Suitable sources | Honest gap |
|--------|------------------|-----------|
| 1. X-ray analysis | OAI, MOST (subject to access approval) | Need images with reliable KL labels and permission to use them; local hospital data would need ethics approval. |
| 2. Clinical risk | OAI, MOST, CHECK, locally collected questionnaires | Variables and outcome definitions must be mapped carefully between sources. |
| 3. IoT movement | Self-collected prototype data; PhysioNet / UCI for pipeline testing | No public dataset matches this exact **ESP32 two-IMU knee** setup with OA labels. |
| 4. Foot pressure | Self-collected prototype data | No public dataset matches the **four-FSR insole** layout. |
| 5. Camera gait | Self-collected video; MediaPipe pre-trained pose | Public pose datasets are not OA-labelled. |

> **Not every dataset contains knee X-rays or ESP32 sensor readings.** Public gait or activity datasets are useful for developing signal processing, but they do not contain this project's sensors or OA labels.

### Types of data

| Type | Description | Key considerations |
|------|-------------|--------------------|
| **Public research datasets** | Collected by research programmes and shared under agreements or licences. | Respect licences and data use agreements; do not redistribute restricted data; cite properly. |
| **Real patient data** | Data from hospitals or clinics. | Requires informed consent and ethics committee approval; must be de-identified; never commit to a public repository. |
| **Self-collected prototype data** | Data recorded by the team with the wearable (for example from volunteers). | Needs consent; labels are usually missing unless a clinician provides them; small and not representative; must not be presented as clinical evidence. |

### Proposed custom sensor dataset fields

Include a field **only when it was actually measured or provided**. Leave unknown values empty (null). **Never fabricate missing values or labels.**

| Field | Type | Description | Notes |
|-------|------|-------------|-------|
| `patient_id` | string | Anonymised participant ID | No names, phone numbers or other identifiers |
| `session_id` | string | Unique recording session | One per recording |
| `timestamp` | int / datetime | Sample time | Define clock source (device vs phone) |
| `age_group` | enum | e.g. 18-30, 31-45, 46-60, 60+ | Banded to reduce identifiability |
| `sensor_position` | enum | thigh, shin, insole | Per sample or per channel |
| `accel_x`, `accel_y`, `accel_z` | float | Acceleration | State units (g or m/s^2) |
| `gyro_x`, `gyro_y`, `gyro_z` | float | Angular velocity | State units (deg/s) |
| `heel_pressure` | float / int | Heel FSR reading | Raw ADC or normalised; state which |
| `inner_forefoot_pressure` | float / int | Inner forefoot FSR | As above |
| `outer_forefoot_pressure` | float / int | Outer forefoot FSR | As above |
| `toe_pressure` | float / int | Toe FSR | As above |
| `walking_speed` | float | Walking speed | Only if measured (e.g. timed walkway) |
| `step_count` | int | Steps in the session | Method must be documented |
| `knee_angle` | float | Knee flexion angle (deg) | Say whether from IMU fusion or video |
| `side` | enum | left / right | Which leg the sensors were on |
| `activity` | enum | e.g. standing, walking, sit-to-stand, stairs | Protocol must be defined |
| `clinical_label` | enum / int | Clinician-provided label | Leave empty unless assessed by a qualified clinician |

---

## IoT Hardware Components

> The wiring and power descriptions below are **conceptual** and meant for prototyping and discussion. They are **not** a manufacturing-ready electrical design. Verify every connection against the datasheets and test on a bench before wearing the device.

### Components and roles

| Component | Qty | Function | Where it is fitted | Why it is needed |
|-----------|-----|----------|--------------------|------------------|
| ESP32 DevKit V1 | 1 | Microcontroller with BLE and Wi-Fi; reads sensors and streams data | In the enclosure near the waist or outer upper thigh | Central controller and wireless link |
| MPU6050 GY-521 | 2 | 3-axis accelerometer + 3-axis gyroscope (IMU) | One on the upper thigh, one on the lower shin | Measures segment motion; knee angle comes from their relative orientation |
| FSR-402 force-sensing resistor | 4 | Resistance falls as applied force rises | Inside the shoe insole: heel, inner forefoot, outer forefoot, toe | Foot pressure distribution |
| 10K resistor | 4 | Fixed resistor of each voltage divider | Near the ESP32 (or on a small board in the enclosure) | Converts FSR resistance into a voltage readable by the ADC |
| Breadboard | 1 | Solderless prototyping | Bench only | Quick experiments; not suitable for the final wearable |
| Jumper wires | As needed | Prototype connections | Bench only | Temporary wiring |
| Rechargeable protected battery (e.g. protected Li-ion / LiPo cell) | 1 | Portable power | Next to the ESP32 in the enclosure | Untethered use |
| TP4056 charging module **with protection** | 1 | Charges the cell and provides protection features | Inside the enclosure, USB port accessible | Safe charging and cell protection |
| Regulated supply / boost converter (if required) | 1 | Conditions the battery voltage to what the ESP32 board expects | Inside the enclosure | A single cell is about 3.0-4.2 V, which may be too low for the board's onboard regulator |
| USB cable | 1 | Programming, power and charging | Bench / charging | Firmware upload and debugging |
| Velcro straps | As needed | Hold sensors and enclosure against the leg | Thigh, shin, waist | Stable, adjustable, skin-friendly mounting |
| Shoe insole | 1 | Carrier for FSRs | In the shoe | Keeps sensors in position |
| Protective enclosure | 1 | Protects electronics and battery, insulates from skin | Waist / outer thigh | Mechanical protection and electrical safety |

### Connections (conceptual)

| Connection | Details |
|------------|---------|
| **I2C bus** | ESP32 **GPIO21 (SDA)** and **GPIO22 (SCL)** (default pins on most ESP32 DevKit V1 boards) to both MPU6050 modules in parallel. |
| **MPU6050 addresses** | Two devices need different I2C addresses. With **AD0 low** the address is **0x68**; with **AD0 high (3.3 V)** it is **0x69**. Tie AD0 of the thigh sensor to GND and AD0 of the shin sensor to 3.3 V (or the reverse). Confirm with an I2C scanner. |
| **MPU6050 power** | Power GY-521 modules from the ESP32 **3.3 V** pin and common **GND**. Keep logic at 3.3 V. |
| **FSR voltage dividers** | For each FSR: **3.3 V -> FSR -> junction -> 10K resistor -> GND**. The junction connects to an **ADC1** input (for example GPIO34, 35, 32, 33). Voltage rises as pressure increases. |
| **Why ADC1** | ESP32 ADC2 channels conflict with Wi-Fi use; ADC1 inputs are the safer choice when Wi-Fi is enabled. |
| **Voltage limits** | ESP32 GPIO and ADC inputs are **3.3 V only**; never apply 5 V to them. Divider output stays below 3.3 V when supplied from 3.3 V. ADC readings are non-linear near the extremes and need attenuation settings and calibration. |
| **Power** | Battery -> protected TP4056 module -> regulator / boost (if required) -> ESP32 supply input. See power notes below. |

```mermaid
flowchart LR
    BAT["Protected Li-ion cell"] --> TP["TP4056 module<br/>with protection"]
    TP --> BST["Regulator / boost<br/>to the board's supply input"]
    BST --> ESP["ESP32 DevKit V1"]

    ESP -->|"3V3 + GND"| IMUS
    subgraph IMUS["I2C bus: SDA GPIO21, SCL GPIO22"]
        IMU1["MPU6050 thigh<br/>AD0 = GND, addr 0x68"]
        IMU2["MPU6050 shin<br/>AD0 = 3V3, addr 0x69"]
    end

    subgraph FSRD["FSR voltage divider, repeated for 4 sensors"]
        V33["3V3"] --> FSRX["FSR-402"] --> NODE["Divider node"] --> R10["10K resistor"] --> GND["GND"]
    end

    ESP -->|"3V3"| V33
    NODE -->|"ADC1 pin: GPIO34 / 35 / 32 / 33"| ESP

    classDef brand fill:#102A43,stroke:#00D9FF,color:#F5FAFF
    classDef power fill:#091525,stroke:#00C9A7,color:#F5FAFF
    class ESP,IMU1,IMU2,FSRX,NODE,R10 brand
    class BAT,TP,BST,V33,GND power
```

### Hardware placement

```text
                     [ Waist / outer upper thigh ]
                  +-----------------------------------+
                  |  Enclosure: ESP32 + battery +     |
                  |  TP4056 + regulator               |
                  +-----------------+-----------------+
                                    |  flexible wires, strapped
                                    |  and strain-relieved
                  +-----------------v-----------------+
                  |  UPPER THIGH   - MPU6050 #1       |  (Velcro strap)
                  +-----------------------------------+
                                  ( knee )
                  +-----------------------------------+
                  |  LOWER SHIN    - MPU6050 #2       |  (Velcro strap)
                  +-----------------+-----------------+
                                    |
                  +-----------------v-----------------+
                  |  SHOE INSOLE: 4 x FSR-402         |
                  |  heel | inner forefoot |          |
                  |  outer forefoot | toe             |
                  +-----------------------------------+
```

Add a photo of the real placement later (see [Screenshots](#screenshots-and-graphical-documentation)).

### Power requirements and safety

- **Do not connect a bare Li-ion / LiPo cell directly** to the ESP32 3.3 V pin or to GPIO pins.
- The DevKit's onboard regulator normally expects roughly 5 V on its supply input. A single cell may sag below what that regulator needs, so a boost converter (set to the correct output and **verified with a multimeter before connecting the ESP32**) may be required. Check your board's documentation.
- ESP32 radio activity causes current peaks of up to a few hundred milliamps. Choose a cell, protection circuit and converter rated for this and **measure the real current draw**.
- Use **protected** cells and a TP4056 variant with protection. Never use damaged or swollen cells; never leave charging unattended.
- Basic TP4056 modules have no power-path management, so **charge with the device switched off** unless your design handles load sharing.
- Insulate all exposed conductors, secure the battery against mechanical damage, keep it away from skin heat and sweat, and place everything in an enclosure.
- Prototype testing on volunteers should follow your institution's safety and ethics requirements.

### Calibration requirements

- **Gyroscope:** record several seconds at rest and subtract the average bias.
- **Accelerometer:** verify offsets and scale (for example with a multi-position static test).
- **Sensor-to-segment alignment:** capture a neutral standing pose to define the zero knee angle.
- **FSRs:** record a no-load baseline; for any absolute force estimate, calibrate with known weights. Otherwise report values as relative.
- **I2C cable length:** thigh-to-shin runs are long for I2C. Start at 100 kHz, use twisted or shielded wiring and test for dropouts. If unreliable, consider reducing pull-up strength, shortening the run or using an I2C extender.
- Recalibrate after re-strapping the sensors.

---

## Software Technology Stack

> A technology is described as **Implemented** only when verified in the repository. The status column below defaults to **Planned**.

### Frontend (website)

| Technology | Role | Status |
|------------|------|--------|
| HTML5 | Page structure | Planned |
| CSS3 | Styling and responsive layout | Planned |
| JavaScript | Interactivity, API calls, live charts | Planned |
| Sass | Maintainable stylesheets | Planned |
| Bootstrap | Responsive components | Planned |
| Three.js | 3D visual elements (e.g. knee model) | Planned |
| GSAP | Animations | Planned |

### Mobile

| Technology | Role | Status |
|------------|------|--------|
| Flutter | Cross-platform app (Android / iOS), BLE, camera, offline storage | Planned |

### Backend

| Technology | Role | Status |
|------------|------|--------|
| Python | Backend language | Planned |
| FastAPI | API framework | Planned |
| REST API | Request/response interface | Planned |
| WebSockets | Live sensor streaming | Planned |

### AI / ML

| Technology | Role | Status |
|------------|------|--------|
| Python | ML language | Planned |
| NumPy | Numerical computing | Planned |
| Pandas | Tabular data handling | Planned |
| Scikit-learn | Classical ML and evaluation | Planned |
| TensorFlow / PyTorch | Deep learning (choose one primary framework) | Planned |
| OpenCV | Image and video processing | Planned |
| MediaPipe | Pose landmark detection | Planned |

### Database

| Technology | Role | Status |
|------------|------|--------|
| SQLite | Local / offline storage (and optional development DB) | Planned |
| PostgreSQL | Central cloud database | Planned |

### IoT

| Technology | Role | Status |
|------------|------|--------|
| ESP32 | Controller | Planned |
| Arduino IDE / ESP-IDF | Firmware toolchain (choose one) | Planned |
| MPU6050 | Motion sensing | Planned |
| FSR sensors | Pressure sensing | Planned |
| Bluetooth Low Energy | Short-range link to the mobile app | Planned |
| Wi-Fi | Link to backend / dashboard | Planned |

---

## Website Modules and Pages

All pages below are **proposed** (Planned) until verified in the repository.

| # | Page | Purpose | Important features |
|---|------|---------|--------------------|
| 1 | **Home / Landing** | Introduce the project | Overview, call to action, safety disclaimer |
| 2 | **About Osteoarthritis** | Public education | Symptoms, risk factors, when to see a doctor |
| 3 | **Technology and IoT** | Explain the system | Architecture, hardware overview, optional Three.js visual |
| 4 | **Patient Registration** | Create a patient record | Consent capture, anonymised ID / QR code, minimal fields |
| 5 | **Patient Dashboard** | Personal overview | Latest results, trends, upcoming screenings |
| 6 | **Start Screening** | Guided session | Questionnaire, device connection, optional X-ray / camera steps |
| 7 | **Live IoT Monitoring** | Real-time sensor view | Live knee angle and pressure charts, signal quality indicators |
| 8 | **Camera Gait Analysis** | Video-based gait view | Camera / video input, landmark overlay, knee angle and step results |
| 9 | **AI Analysis** | Results from the modules | Per-module outputs, confidence, explanations, limitations notice |
| 10 | **Patient Records** | History | Search, session list, authorised access only |
| 11 | **Reports** | Documents | Generate / download PDF reports, report history |
| 12 | **Settings and Awareness** | Preferences and guidance | Language (EN / HI / MR), privacy settings, awareness material |

---

## Mobile Application Modules

| Module | Description | Status |
|--------|-------------|--------|
| Patient registration | Create records with consent | Planned |
| Patient ID / QR code | Anonymised ID displayed and scannable | Planned |
| ESP32 BLE connection | Scan, pair and reconnect to the wearable | Planned |
| Live sensor monitoring | Real-time charts of knee angle and pressure | Planned |
| Camera gait analysis | On-device or server-assisted pose analysis | Planned |
| AI screening | Run supported modules and show results | Planned |
| Patient history | Browse earlier sessions | Planned |
| PDF reports | Generate and share reports | Planned |
| Offline SQLite storage | Local data with sync status flags | Planned |
| Automatic synchronization | Background sync when connected | Planned |
| Notifications | Follow-up and sync reminders | Planned |
| Language support | English, Hindi, Marathi | Planned |

---

## Offline and Online Architecture

OsteoCare AI uses a **hybrid, local-first** design: the app is usable without internet and synchronises when a connection is available.

| Mode | Capabilities |
|------|--------------|
| **Offline** | Local patient records; SQLite storage; sensor data collection over BLE; screening history; PDF report generation; local AI inference **only for models that can run on the device** (for example a compact model exported for mobile). |
| **Online** | FastAPI backend; PostgreSQL database; cloud synchronization; website dashboard; backup; role-based, authorised access; heavier server-side models. |

```mermaid
sequenceDiagram
    autonumber
    participant App as Mobile App
    participant DB as Local SQLite
    participant API as FastAPI Backend
    participant PG as PostgreSQL

    App->>DB: Save record with sync_status = pending
    App->>App: Check connectivity
    alt Online
        App->>API: Send batch with idempotency keys
        API->>PG: Insert or update records
        PG-->>API: Result for each record
        API-->>App: accepted, duplicate or conflict
        App->>DB: Update sync_status per record
    else Offline
        App->>DB: Keep records in the sync queue
        Note over App,DB: Retry automatically when connectivity returns
    end
```

### Synchronization design (proposed)

| Topic | Approach |
|-------|----------|
| **Identifiers** | Every record gets a client-generated UUID, so records can be created offline without ID collisions. |
| **Duplicate prevention** | Idempotency key per record; unique constraint on the record UUID server-side. Re-sending the same record is harmless. |
| **Immutable records** | Sensor sessions, screening results and reports are append-only, so they cannot conflict. |
| **Editable records** | Patient profile fields carry `version` and `updated_at`. If both sides changed a field, the server flags a conflict instead of silently overwriting; non-clinical fields may use last-write-wins, clinical fields need manual review. |
| **Sync status** | `pending`, `syncing`, `synced`, `failed`, `conflict`, shown in the app so users know what has reached the server. |
| **Retries** | Exponential backoff; failed items stay queued and visible. |
| **Large files** | X-rays and videos use resumable or chunked upload where possible. |

---

## Data Privacy and Healthcare Safety

| Area | Practice |
|------|----------|
| **Patient consent** | Explicit, recorded consent before any data collection; purpose and withdrawal explained in plain language. |
| **Anonymised IDs** | Random patient IDs that contain no personal information; any mapping to real identities is stored separately with stricter access. |
| **Data minimisation** | Collect only what each module needs (for example age group instead of exact date of birth). |
| **Secure storage** | Access-controlled databases; encryption at rest **where implemented**; secrets stored outside source code. |
| **Secure transfer** | HTTPS/TLS for all network traffic (planned). |
| **Access control** | Role-based permissions (patient, health worker, clinician, admin); audit logging of access (planned). |
| **No public upload of identifiable X-rays** | Strip names, IDs and metadata (DICOM tags, EXIF) before use; never commit patient images to a public repository. |
| **Dataset licensing** | Follow each dataset's licence and data use agreement; do not redistribute restricted data. |
| **Medical limitations** | Outputs are screening support only; uncertainty and limitations are shown to the user. |
| **Doctor review** | Every report states that results should be reviewed by a qualified doctor. |

> Do **not** claim regulatory approval, certification or clinical validation without documented evidence. Depending on how the software is used, regulations such as India's **Digital Personal Data Protection Act, 2023**, medical-device software rules and ICMR guidance on AI in healthcare may apply. Seek qualified legal and ethics advice before any real-patient deployment, and obtain ethics committee approval before collecting human-subject data.

---

## Project Folder Structure

> **Suggested structure.** Replace this tree with the real repository layout once verified.

```text
osteocare-ai/
├── frontend/            # Website: HTML, CSS/Sass, JavaScript, Three.js, GSAP
├── mobile_app/          # Flutter application
├── backend/             # FastAPI service, database models, sync logic
├── ai_models/           # Training code, notebooks, model configs, exported models
├── datasets/            # Dataset documentation and schemas (NO restricted or patient data)
├── iot_firmware/        # ESP32 firmware, wiring notes, calibration tools
├── docs/                # Detailed architecture, hardware, dataset and API docs
├── assets/              # Images, diagrams, logos used in documentation
│   └── images/
├── tests/               # Unit, API, integration and hardware test plans
├── .gitignore
├── LICENSE              # To be added
└── README.md
```

| Folder | Purpose |
|--------|---------|
| `frontend/` | Website pages, styles, scripts and 3D/animation assets. |
| `mobile_app/` | Flutter code: UI, BLE, camera, local database, sync client. |
| `backend/` | REST and WebSocket API, authentication, database layer, report generation, sync endpoint. |
| `ai_models/` | Preprocessing, training, evaluation, inference code and model cards for each module. |
| `datasets/` | Data dictionaries, download instructions and licence notes. Large or restricted data stays out of Git. |
| `iot_firmware/` | Sketch / ESP-IDF project, sensor drivers, calibration routines, BLE/Wi-Fi protocol description. |
| `docs/` | Long-form documentation: architecture, hardware, datasets, API, models, privacy, testing. |
| `assets/` | Banner, logo, screenshots and exported diagrams. |
| `tests/` | Automated and manual test cases and results. |

---

## Installation and Setup Guide

> **Placeholders and examples.** Commands below are **examples**. File names such as `requirements.txt` and the app module path are **assumptions** that must be confirmed against the repository. Do not put real keys or passwords in the README.

### 1. Prerequisites

| Tool | Purpose | Notes |
|------|---------|-------|
| Git | Clone the repository | |
| Python 3.10+ (suggested) | Backend and AI | Confirm the version your code needs |
| Node.js (optional) | Sass compilation or frontend tooling | Only if used |
| Flutter SDK | Mobile app | Run `flutter doctor` |
| Arduino IDE or ESP-IDF | ESP32 firmware | |
| PostgreSQL (optional) | Production-style database | SQLite is enough for local experiments |

### 2. Clone the repository

```bash
git clone [ADD REPOSITORY URL]
cd [ADD REPOSITORY FOLDER]
```

### 3. Create a Python virtual environment

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
# If scripts are blocked: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 4. Install dependencies

```bash
# Example only: use the dependency file that really exists in the repository
pip install --upgrade pip
pip install -r backend/requirements.txt
```

### 5. Configure environment variables

Create a `.env` file (never commit it). **Example names and placeholder values only:**

```dotenv
DATABASE_URL=sqlite:///./osteocare.db
# DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DBNAME
SECRET_KEY=[GENERATE_A_LONG_RANDOM_SECRET]
MODEL_DIR=ai_models/weights
ALLOWED_ORIGINS=http://localhost:5500
```

### 6. Run the backend

```bash
cd backend
# Example: adjust "app.main:app" to the real module path
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

FastAPI normally serves interactive API docs at `http://localhost:8000/docs`.

### 7. Run the website

```bash
cd frontend
# Example: simple static server
python3 -m http.server 5500          # Linux / macOS
py -m http.server 5500               # Windows
# If Sass is used (example): npx sass scss:css --watch
```

### 8. Run the mobile app

```bash
cd mobile_app
flutter pub get
flutter run
```

BLE requires a **physical** Android/iOS device; emulators generally cannot connect to Bluetooth peripherals.

### 9. Upload / configure AI models

- Place trained model files in the directory set by `MODEL_DIR` (for example `ai_models/weights/`).
- Do **not** commit large weights or models trained on restricted data; document how to obtain or retrain them.
- Record model name, version, training data source and evaluation results in a model card.

### 10. Connect the ESP32

1. Install the ESP32 board support in Arduino IDE (Boards Manager: "esp32" by Espressif Systems).
2. Select **ESP32 Dev Module** (or the board matching your DevKit) and the correct port.
3. Install the required libraries (see [ESP32 Firmware Documentation](#esp32-firmware-documentation)).
4. Open the firmware sketch from `iot_firmware/` and upload it.
5. Open the Serial Monitor (baud rate as set in the sketch) to confirm sensors are detected.

### 11. Run the prototype

1. Start the backend (step 6) and the website or mobile app.
2. Power the wearable and confirm it advertises over BLE or joins Wi-Fi.
3. Register a **test** patient using dummy data and record consent.
4. Perform calibration (standing still in neutral pose).
5. Start a screening session and watch the live data.
6. Review results and generate a report.

### 12. Troubleshooting

| Problem | Likely cause | What to try |
|---------|--------------|-------------|
| `python` / `pip` not found | Python not on PATH | Use `python3` / `py`; reinstall with PATH option |
| Virtual environment will not activate (Windows) | PowerShell execution policy | Use the process-scoped policy command above |
| Dependency install fails | Version mismatch | Check supported Python versions; upgrade pip |
| Backend starts but frontend cannot reach it | CORS or wrong URL | Check `ALLOWED_ORIGINS` and API base URL |
| ESP32 not listed as a port | Cable is charge-only or driver missing | Use a data USB cable; install the CP210x / CH340 driver |
| Upload fails or hangs | Boot mode | Hold the BOOT button while uploading |
| MPU6050 not detected | Wrong wiring or address | Run an I2C scanner; check SDA/SCL, 3.3 V, AD0 levels |
| Both IMUs read the same data | Both on the same address | Set AD0 differently on the two modules |
| Noisy or dropped I2C data | Long wires | Lower clock to 100 kHz; twist/shield wires; secure connectors |
| FSR readings are always 0 or max | Divider miswired | Check 3.3 V -> FSR -> node -> 10K -> GND and the ADC pin |
| Analog values jump when Wi-Fi is on | ADC2 pin used | Use ADC1 pins (GPIO32-39) |
| Device browns out / resets | Weak power supply | Check battery, regulator and current capability |
| BLE device not visible | Not advertising / phone permissions | Reset device; grant Bluetooth and location permissions |

---

## ESP32 Firmware Documentation

> Library names and code are **options and illustrations** to guide development. They are not copied from the repository.

### Setup and libraries

| Need | Options |
|------|---------|
| Board support | ESP32 by Espressif Systems (Arduino core) or ESP-IDF |
| I2C | `Wire` (built in) |
| MPU6050 driver | Adafruit MPU6050 + Adafruit Unified Sensor, or another maintained MPU6050 library |
| JSON | ArduinoJson |
| BLE | Built-in ESP32 BLE library or NimBLE-Arduino |
| Wi-Fi / WebSocket | Built-in `WiFi`; a WebSocket client library if streaming to the backend |

### Initialisation and sampling

- **I2C:** start `Wire` on SDA 21 / SCL 22; use 100 kHz first, then try 400 kHz only if the wiring is reliable.
- **MPU6050:** initialise each module at its own address (0x68 and 0x69); set accelerometer and gyroscope ranges and a digital low-pass filter appropriate for walking.
- **FSR (ADC):** use 12-bit resolution and suitable attenuation on ADC1 pins; average several samples per reading to reduce noise.
- **Sampling rate:** choose a fixed rate (for example 50-100 Hz, to be decided and tested) and timestamp every sample.

<details>
<summary><b>Illustrative initialisation sketch (not repository code, untested)</b></summary>

```cpp
#include <Wire.h>
#include <Adafruit_MPU6050.h>

Adafruit_MPU6050 imuThigh;   // AD0 = GND  -> 0x68
Adafruit_MPU6050 imuShin;    // AD0 = 3V3  -> 0x69

const int FSR_PINS[4] = {34, 35, 32, 33};  // heel, inner forefoot, outer forefoot, toe

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  Wire.setClock(100000);                    // start conservatively

  if (!imuThigh.begin(0x68, &Wire)) Serial.println("Thigh IMU not found");
  if (!imuShin.begin(0x69, &Wire))  Serial.println("Shin IMU not found");

  analogReadResolution(12);
  for (int i = 0; i < 4; i++) analogSetPinAttenuation(FSR_PINS[i], ADC_11db);
}

void loop() {
  sensors_event_t a1, g1, t1, a2, g2, t2;
  imuThigh.getEvent(&a1, &g1, &t1);
  imuShin.getEvent(&a2, &g2, &t2);
  int fsr[4];
  for (int i = 0; i < 4; i++) fsr[i] = analogRead(FSR_PINS[i]);
  // TODO: apply calibration, format as JSON, send over BLE / Wi-Fi
  delay(20);                                // about 50 Hz, example only
}
```

</details>

### Calibration

1. With the leg still, average gyro readings for a few seconds and store offsets.
2. Record a neutral standing pose to define zero knee angle.
3. Record FSR no-load baselines; optionally calibrate with known weights.
4. Store calibration values with the session so results are reproducible.

### Data format and transmission

- Send compact JSON (or a binary format if bandwidth demands it) with a device ID, session ID and timestamps.
- **BLE:** a custom GATT service with a notify characteristic; keep packets small and batch samples.
- **Wi-Fi:** WebSocket or HTTP to the backend for live monitoring when on a network.
- Include a sequence number so missing packets can be detected.

<details>
<summary><b>Example sensor output (illustrative sample data, not real measurements)</b></summary>

```json
{
  "_note": "ILLUSTRATIVE SAMPLE ONLY - not measured data",
  "device_id": "ESP32-DEMO-01",
  "session_id": "SESSION-DEMO-0001",
  "patient_id": "ANON-0000",
  "seq": 1024,
  "t_ms": 120450,
  "side": "right",
  "thigh_imu": { "ax": 0.02, "ay": -0.98, "az": 0.10, "gx": 1.5, "gy": -0.4, "gz": 0.2 },
  "shin_imu":  { "ax": 0.05, "ay": -0.95, "az": 0.22, "gx": 3.1, "gy": 0.8,  "gz": -0.5 },
  "fsr_raw": { "heel": 1820, "inner_forefoot": 640, "outer_forefoot": 710, "toe": 120 },
  "units": { "accel": "g", "gyro": "deg/s", "fsr": "adc_counts_0_4095" }
}
```

</details>

### Firmware troubleshooting

| Symptom | Check |
|---------|-------|
| Garbage text in Serial Monitor | Baud rate mismatch |
| IMU init fails | Wiring, address, power, I2C scanner |
| Random resets | Power supply and brown-out behaviour |
| Missing BLE packets | Packet size, connection interval, phone distance |
| Drifting knee angle | Recalibrate; review fusion filter parameters |

---

## API Documentation

> All endpoints below are **proposed**. Mark each as verified only after confirming it in the backend code (or the generated `/docs` page).

Base path (proposed): `/api/v1` &nbsp;|&nbsp; Authentication (proposed): token-based (e.g. JWT) with role checks.

| Purpose | Method | Endpoint | Status |
|---------|--------|----------|--------|
| Patient registration | `POST` | `/api/v1/patients` | Proposed |
| Patient details | `GET` | `/api/v1/patients/{patient_id}` | Proposed |
| Start a screening session | `POST` | `/api/v1/sessions` | Proposed |
| Upload sensor data | `POST` | `/api/v1/sessions/{session_id}/sensor-data` | Proposed |
| Live sensor stream | `WS` | `/ws/live/{session_id}` | Proposed |
| X-ray upload | `POST` | `/api/v1/xray/upload` | Proposed |
| X-ray AI analysis | `POST` | `/api/v1/analysis/xray` | Proposed |
| Clinical risk analysis | `POST` | `/api/v1/analysis/clinical` | Proposed |
| Gait analysis | `POST` | `/api/v1/analysis/gait` | Proposed |
| Screening results | `GET` | `/api/v1/screenings/{screening_id}/results` | Proposed |
| PDF report | `GET` | `/api/v1/reports/{screening_id}/pdf` | Proposed |
| Offline synchronization | `POST` | `/api/v1/sync` | Proposed |

<details>
<summary><b>Example request and response (illustrative, proposed contract)</b></summary>

`POST /api/v1/patients`

```json
{
  "consent_given": true,
  "age_group": "46-60",
  "sex": "[OPTIONAL]",
  "height_cm": 165,
  "weight_kg": 70,
  "preferred_language": "mr"
}
```

Response (proposed):

```json
{
  "patient_id": "ANON-7F3A9C",
  "created_at": "[ISO-8601 TIMESTAMP]"
}
```

`POST /api/v1/sync` (proposed)

```json
{
  "client_id": "[DEVICE UUID]",
  "records": [
    { "record_uuid": "[UUID]", "type": "screening", "version": 1, "payload": { } }
  ]
}
```

</details>

---

## Model Training and Evaluation

> **No performance numbers are reported in this README.** Add results only from real, reproducible experiments, together with the data version and configuration that produced them.

### Data preparation

| Step | Practice |
|------|----------|
| **Data cleaning** | Remove corrupt files and duplicates; verify labels; document exclusions. |
| **Missing values** | Report missingness; use justified imputation (median, model-based) or drop; never invent labels. Add missing-indicator features where useful. |
| **Image preprocessing** | De-identify, standardise orientation and size, normalise intensities, optional CLAHE, augmentation (small rotations, brightness, flips only where anatomically valid) on the training set only. |
| **Feature engineering** | Clinical: BMI, interaction terms, categorical encoding. Signals: windowing, filtering, gait-cycle features (range of motion, cadence, variability, symmetry), pressure-zone ratios. |

### Splitting and validation

| Topic | Practice |
|-------|----------|
| **Train / validation / test split** | Fixed seed; test set untouched until final evaluation. |
| **Patient-level separation** | All images, knees and sessions from one patient belong to a single split. Otherwise the model can memorise patients and the metrics will be misleadingly high. |
| **Class balance** | Stratify by KL grade or outcome; consider class weights. |
| **Cross-validation** | Patient-grouped k-fold for small datasets. |
| **External validation** | Evaluate on data from a different site or device when possible. |

### Metrics

| Metric | Meaning | Use |
|--------|---------|-----|
| Accuracy | Share of correct predictions | Misleading when classes are imbalanced |
| Precision | Of predicted positives, how many are correct | Controls false alarms |
| Recall (sensitivity) | Of actual positives, how many are found | Important for screening |
| F1-score | Harmonic mean of precision and recall | Balanced summary |
| Confusion matrix | Counts of correct / incorrect per class | Shows which KL grades are confused |
| ROC-AUC | Ranking quality across thresholds | Binary or one-vs-rest tasks |
| Weighted kappa / MAE | Agreement for ordered grades | Suited to KL grading |
| Calibration | Whether probabilities match reality | Needed for risk scores |

### Results (to be filled from real experiments)

| Module | Model | Data version | Metric | Result |
|--------|-------|--------------|--------|--------|
| 1. X-ray | `[ADD]` | `[ADD]` | `[ADD]` | `[NOT YET MEASURED]` |
| 2. Clinical | `[ADD]` | `[ADD]` | `[ADD]` | `[NOT YET MEASURED]` |
| 3-5. Signals / video | `[ADD]` | `[ADD]` | `[ADD]` | `[NOT YET MEASURED]` |

### Limitations and reproducibility

- Small, single-site or volunteer data limit generalisation; labels can be subjective.
- Performance on research datasets does not guarantee performance in clinics.
- Record random seeds, library versions, data versions, configuration files and model cards.
- Keep training scripts and notebooks in version control so any reported number can be regenerated.

---

## Screenshots and Graphical Documentation

> This README is a **single file with no local images**, so nothing here can show a broken image. The table below lists the screenshots to capture. When you have real, anonymised images, save them as `assets/images/<file name>` and add them with `![Alt text](assets/images/<file name>)`. Never include real patient information in screenshots.

| # | Visual | Suggested file | What to capture | Status |
|---|--------|----------------|-----------------|--------|
| 1 | Project home page | `assets/images/homepage.png` | Landing page with safety disclaimer visible | Not added |
| 2 | Patient dashboard | `assets/images/dashboard.png` | Dashboard with **dummy** patient data | Not added |
| 3 | Registration page | `assets/images/registration.png` | Registration and consent step | Not added |
| 4 | AI X-ray analysis | `assets/images/xray-analysis.png` | Anonymised or public-dataset X-ray with KL estimate and explanation | Not added |
| 5 | IoT hardware prototype | `assets/images/iot-hardware.png` | Photo of the assembled wearable | Not added |
| 6 | ESP32 sensor setup | `assets/images/esp32-setup.png` | ESP32 with IMUs and FSR wiring | Not added |
| 7 | Hardware placement | `assets/images/hardware-placement.png` | Sensors on thigh, shin and insole | Not added |
| 8 | Live sensor monitoring | `assets/images/live-monitoring.png` | Live knee angle and pressure charts | Not added |
| 9 | Camera gait analysis | `assets/images/gait-analysis.png` | Pose landmark overlay with results | Not added |
| 10 | AI results | `assets/images/ai-results.png` | Per-module results page | Not added |
| 11 | Patient report | `assets/images/patient-report.png` | Sample PDF report with dummy data | Not added |
| 12 | Mobile application | `assets/images/mobile-app.png` | Key app screens | Not added |
| 13 | Exported architecture (optional) | `assets/images/architecture.png` | PNG export of the architecture diagram | Not added |

### Diagram index

| Diagram | Location |
|---------|----------|
| System architecture | [System Architecture](#system-architecture) |
| Offline / online data flow | [System Architecture](#system-architecture) |
| Data flow | [System Architecture](#system-architecture) |
| Patient workflow | [Complete System Workflow](#complete-system-workflow) |
| AI pipeline | [AI and Machine Learning Modules](#ai-and-machine-learning-modules) |
| IoT hardware connections | [IoT Hardware Components](#iot-hardware-components) |
| Offline / online synchronization | [Offline and Online Architecture](#offline-and-online-architecture) |
| Project development roadmap | [Project Roadmap](#project-roadmap) |

---

## Testing and Validation

> **No test is claimed as passed.** Update the "Status" column with real outcomes and link to test reports.

| Area | What to verify | Suggested tools | Status |
|------|----------------|-----------------|--------|
| Unit testing | Preprocessing, feature extraction, risk-score logic, sync logic | pytest, Flutter test | Not verified |
| API testing | Endpoints, auth, validation errors, schema | FastAPI TestClient, Postman / HTTP client | Not verified |
| Sensor testing | IMU axes and units, FSR response, noise, calibration repeatability | Bench tests, known angles and loads | Not verified |
| BLE connection testing | Pairing, reconnection, packet loss, range, throughput | nRF Connect, real phones | Not verified |
| Data validation | Schema, ranges, timestamps, missing data | Pydantic, custom checks | Not verified |
| Model evaluation | Metrics on held-out, patient-separated data | scikit-learn, notebooks | Not verified |
| Offline mode testing | Full session with no network; data intact afterwards | Airplane mode tests | Not verified |
| Online synchronization testing | No duplicates, conflict handling, retry after failure | Scripted sync scenarios | Not verified |
| User interface testing | Usability, language switching, accessibility | Manual testing, user feedback | Not verified |
| Prototype demonstration testing | Full end-to-end run on the final hardware | Demo checklist | Not verified |

---

## Project Roadmap

Check boxes **only after verifying progress in the repository**.

- [ ] Project planning
- [ ] Dataset collection
- [ ] Dataset preprocessing
- [ ] AI model development
- [ ] ESP32 hardware integration
- [ ] Sensor data collection
- [ ] Backend development
- [ ] Website development
- [ ] Mobile application development
- [ ] Offline functionality
- [ ] Cloud synchronization
- [ ] Integration testing
- [ ] Prototype validation
- [ ] Final SIH demonstration

```mermaid
flowchart LR
    P1["Phase 1<br/>Planning and datasets"] --> P2["Phase 2<br/>Hardware and sensing"]
    P2 --> P3["Phase 3<br/>AI model development"]
    P3 --> P4["Phase 4<br/>Backend, web and mobile"]
    P4 --> P5["Phase 5<br/>Offline and sync"]
    P5 --> P6["Phase 6<br/>Integration and validation"]
    P6 --> P7["Phase 7<br/>SIH demonstration"]

    classDef phase fill:#102A43,stroke:#00D9FF,color:#F5FAFF
    class P1,P2,P3,P4,P5,P6,P7 phase
```

### Pre-publication checklist

<details>
<summary><b>Audit the repository before marking any feature as Implemented</b></summary>

| # | Check | How to verify |
|---|-------|---------------|
| 1 | Real folder structure | `tree -L 2` (Linux/macOS) or `tree /F` (Windows) |
| 2 | Backend runs and endpoints exist | Start the server; compare routes with the API table |
| 3 | Dependencies | Read `requirements.txt`, `pubspec.yaml`, `package.json`, firmware library list |
| 4 | Website pages and mobile features | Open every page; test BLE, camera and offline mode on a physical phone |
| 5 | Firmware | Flash the ESP32; confirm both IMUs and all 4 FSRs report data |
| 6 | Models | Confirm model files and training scripts exist; re-run evaluation |
| 7 | Screenshots | Add real, anonymised images (see the Screenshots section) |
| 8 | Tests | Run suites and record real results |
| 9 | Secrets and patient data | Search the Git history for keys, passwords and patient data |
| 10 | Licence and team | Choose a licence; fill team names and profile links with permission |

Status rules: **Implemented** = works end-to-end and you have seen it work; **In Development** = code exists but is incomplete or untested; **Planned** = designed only.

</details>

---

## Team and Contributions

Team name: `[ADD TEAM NAME]`

| Role | Name | GitHub | Responsibilities |
|------|------|--------|------------------|
| Project Lead | `[ADD NAME]` | `[ADD PROFILE LINK]` | Planning, coordination, presentation |
| AI/ML Developer | `[ADD NAME]` | `[ADD PROFILE LINK]` | Models, datasets, evaluation |
| IoT Developer | `[ADD NAME]` | `[ADD PROFILE LINK]` | ESP32 hardware and firmware |
| Website Developer | `[ADD NAME]` | `[ADD PROFILE LINK]` | Web dashboard |
| Mobile App Developer | `[ADD NAME]` | `[ADD PROFILE LINK]` | Flutter application |
| Backend Developer | `[ADD NAME]` | `[ADD PROFILE LINK]` | API, database, synchronization |

Mentor / guide: `[ADD NAME, IF ANY]` &nbsp;|&nbsp; Institution: `[ADD INSTITUTION]`

---

## Future Scope

- More advanced AI models and systematic model comparison.
- Improved sensor calibration and sensor fusion.
- Larger, consented, multi-site datasets with clinician-verified labels.
- Prospective clinical validation studies.
- Additional wearable sensors (for example ankle or hip).
- Long-term patient monitoring and trend analysis.
- A dedicated doctor dashboard with review and annotation tools.
- Broader multilingual healthcare support.
- Improved explainable AI (clear visual and textual explanations).
- Secure, compliant cloud deployment.

---

## Challenges and Limitations

| Challenge | Impact |
|-----------|--------|
| No public dataset matches the custom wearable | Sensor modules start as descriptive tools; supervised OA classification needs new labelled data. |
| Label quality and subjectivity (KL grading, symptom scores) | Limits achievable model reliability. |
| Low-cost sensor accuracy (FSR drift, IMU drift) | Measurements are indicative, not laboratory-grade. |
| Sensor placement and soft-tissue motion | Alters knee-angle estimates between sessions. |
| 2D camera pose estimation | Angles depend on camera viewpoint and lighting. |
| Small prototype datasets | Poor generalisation; risk of overfitting. |
| Single-leg sensor set | Left/right symmetry needs repeated measurement or extra hardware. |
| Connectivity and device diversity | Sync, BLE behaviour and performance vary across phones. |
| Regulatory and clinical validation | Not claimed; required before any real clinical use. |

---

## Ethical Considerations

- **Informed consent** and the right to withdraw data.
- **Fairness:** avoid bias across age, sex, body type, skin tone (for video) and regions; evaluate subgroups where data allows.
- **Transparency:** communicate uncertainty and limitations clearly to users.
- **Human oversight:** results support, never replace, clinical judgement.
- **Avoiding harm:** false reassurance and false alarms are both risks; wording should encourage appropriate medical consultation.
- **Data stewardship:** use data only for the consented purpose; respect licences.
- **Ethics approval:** obtain institutional ethics approval for any human-subject data collection.

---

## Security

- Keep secrets (keys, passwords, tokens) in environment variables or a secrets manager; never commit them.
- Use HTTPS/TLS, strong password hashing, token expiry and role-based access control.
- Validate and sanitise all inputs, including uploaded files (type and size checks).
- Restrict BLE pairing and verify device identity where possible.
- Encrypt sensitive data at rest where supported; secure backups.
- Keep dependencies updated and scan them for known vulnerabilities.
- Log access to patient data and review logs.
- **Report vulnerabilities privately** to `[ADD SECURITY CONTACT EMAIL]`; do not open public issues containing sensitive details.

---

## Contributing

Contributions are welcome once the repository is public.

1. Fork the repository and create a branch: `git checkout -b feature/short-description`.
2. Make focused changes with tests and documentation updates.
3. Never commit patient data, restricted datasets, credentials or large binaries.
4. Open a pull request describing what changed, why and how it was tested.
5. Be respectful and follow the project's code of conduct (`[ADD CODE_OF_CONDUCT.md]`).

---

## Development Guidelines

| Area | Guideline |
|------|-----------|
| Branching | `main` stable, `develop` integration, feature branches from `develop` |
| Commits | Short, imperative messages; Conventional Commits style is recommended |
| Python style | Format with Black, lint with Ruff or Flake8, add type hints |
| Dart / Flutter | `dart format` and `flutter analyze` |
| Firmware | Keep pin maps and constants in one config file; comment units |
| Documentation | Update README and `docs/` with every user-visible change |
| Status honesty | Change feature status only after verification |
| Reproducibility | Fix seeds, version data and record configurations |
| Data hygiene | Keep `.gitignore` covering datasets, models, `.env` and patient files |

---

## License

`[ADD LICENSE, e.g. MIT / Apache-2.0 / other]`

No licence has been chosen yet. Choose one deliberately, add a `LICENSE` file, and check that it is compatible with the licences of the datasets, models and libraries you use. Dataset licences are separate from the code licence.

---

## Acknowledgements

- Smart India Hackathon 2026 organisers and the problem statement providers (`[ADD DETAILS]`).
- Mentors, clinicians and volunteers who supported the project (`[ADD NAMES WITH PERMISSION]`).
- The teams behind the research datasets listed above (OAI, MOST, CHECK, KNOAP 2020, PhysioNet, UCI, KIMORE, COCO).
- Open-source communities behind FastAPI, Flutter, OpenCV, MediaPipe, scikit-learn, TensorFlow / PyTorch and the ESP32 ecosystem.

---

## References

**Clinical and methods**

1. Kellgren JH, Lawrence JS. *Radiological assessment of osteo-arthrosis.* Annals of the Rheumatic Diseases. 1957;16(4):494-502.
2. Tiulpin A, Thevenot J, Rahtu E, Lehenkari P, Saarakkala S. *Automatic knee osteoarthritis diagnosis from plain radiographs: a deep learning-based approach.* Scientific Reports. 2018;8:1727.

**Datasets**

3. Osteoarthritis Initiative: https://nda.nih.gov/oai/
4. Multicenter Osteoarthritis Study: https://mostonline.ucsf.edu/
5. CHECK study: https://www.check-research.com/
6. KNOAP 2020: https://knoap2020.grand-challenge.org/Data/
7. PhysioNet: https://physionet.org/
8. UCI Machine Learning Repository: https://archive.ics.uci.edu/
9. KIMORE: https://aimagelab.unimore.it/imagelab/page.asp?IdPage=23
10. COCO: https://cocodataset.org/

**Tools and documentation**

11. FastAPI: https://fastapi.tiangolo.com/
12. Flutter: https://flutter.dev/
13. OpenCV: https://opencv.org/
14. MediaPipe: https://developers.google.com/mediapipe
15. scikit-learn: https://scikit-learn.org/
16. Espressif (ESP32 documentation and datasheets): https://www.espressif.com/
17. MPU6050 datasheet (TDK InvenSense) and FSR-402 datasheet (Interlink Electronics): obtain the current versions from the manufacturers.
18. Smart India Hackathon: https://www.sih.gov.in/

> Verify all links before release; add further references used in your own work.

---

## Contact

| | |
|---|---|
| Team | `[ADD TEAM NAME]` |
| Email | `[ADD CONTACT EMAIL]` |
| Repository | `[ADD REPOSITORY URL]` |
| Issues | `[ADD ISSUES URL]` |
| Demo | `[ADD DEMO URL]` |

---

## Disclaimer

OsteoCare AI is a research and educational prototype developed for the Smart India Hackathon. It is intended for **screening support and monitoring only**. It **does not provide a medical diagnosis**, is **not a substitute for professional medical advice, examination or treatment**, and **has not been clinically validated or approved by any regulatory authority** unless and until documented evidence says otherwise. Do not delay or ignore medical advice because of any output from this system. If you have joint pain, swelling or difficulty moving, consult a qualified healthcare professional.

Example data, wiring descriptions and API endpoints in this document are illustrative and must be verified before use.

---

## Final Project Summary

OsteoCare AI brings together knee X-ray analysis, clinical risk assessment, wearable IoT movement and pressure sensing, and camera-based gait analysis in a local-first platform with a web dashboard and a mobile app. Each AI module is developed and evaluated independently, results are presented transparently with their limitations, and a qualified clinician remains the decision-maker. The goal is accessible, objective, privacy-conscious screening support for early knee osteoarthritis, with documentation that keeps every claim tied to evidence.

<div align="center">

**OsteoCare AI** &nbsp;|&nbsp; Smart India Hackathon 2026 &nbsp;|&nbsp; Problem Statement SIH26004

</div>
