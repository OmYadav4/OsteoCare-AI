<div align="center">

# OsteoCare AI

### AI-Assisted Early Detection and Monitoring System for Knee Osteoarthritis

*Screening support and movement monitoring, combining AI, IoT sensing and clinical data.*

<img src="https://img.shields.io/badge/Smart_India_Hackathon-2026-00D9FF?style=for-the-badge&labelColor=050B14" alt="Smart India Hackathon 2026">
<img src="https://img.shields.io/badge/Problem_Statement-SIH26004-00C9A7?style=for-the-badge&labelColor=050B14" alt="SIH26004">
<img src="https://img.shields.io/badge/Domain-AI_%2B_IoT_%2B_Healthcare-0A84FF?style=for-the-badge&labelColor=050B14" alt="AI, IoT and Healthcare">
<br>
<img src="https://img.shields.io/badge/Software-Tested-00C9A7?style=flat-square&labelColor=050B14" alt="Software tested">
<img src="https://img.shields.io/badge/Hardware-Testing_Pending-F5A623?style=flat-square&labelColor=050B14" alt="Hardware testing pending">
<img src="https://img.shields.io/badge/Use-Screening_Support_Only-E5484D?style=flat-square&labelColor=050B14" alt="Screening support only">
<br><br>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
<img src="https://img.shields.io/badge/TensorFlow-FF6F00?style=flat-square&logo=tensorflow&logoColor=white" alt="TensorFlow">
<img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn">
<img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
<img src="https://img.shields.io/badge/ESP32-E7352C?style=flat-square&logo=espressif&logoColor=white" alt="ESP32">

</div>

> [!IMPORTANT]
> OsteoCare AI is a screening and monitoring support prototype. It is not a medical device, does not give a diagnosis and does not replace a doctor. It has not been clinically validated.

## Table of Contents

- [Overview](#overview)
- [Features and Status](#features-and-status)
- [System Architecture](#system-architecture)
- [Workflow](#workflow)
- [AI and ML Modules](#ai-and-ml-modules)
- [Hardware](#hardware)
- [Technology Stack](#technology-stack)
- [Pages and Roles](#pages-and-roles)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [API](#api)
- [Testing](#testing)
- [Limitations](#limitations)
- [Roadmap](#roadmap)
- [Team](#team)
- [Credits](#credits)

## Overview

Knee osteoarthritis is often noticed late, specialist access is limited and objective movement data is rarely available. OsteoCare AI combines a website, a FastAPI server and a low-cost ESP32 wearable with two motion sensors to give structured screening support for review by a doctor.

## Features and Status

| Feature | Status |
|---|---|
| Patient registration, sign-in and records | Implemented |
| Patient, doctor and administrator roles, audit log | Implemented |
| Doctor review of patients | Implemented |
| Rule-based movement screening and report | Implemented |
| Risk level model (synthetic training data) | Implemented |
| Knee X-ray KL grade estimate with Grad-CAM | Implemented |
| Camera gait analysis (GaitVision) | Implemented |
| Messages and help assistant (needs a Gemini key) | Implemented |
| English, Hindi and Marathi help page | Implemented |
| ESP32 live knee angle monitoring | Software ready, hardware testing pending |

## System Architecture

```mermaid
flowchart LR
    U([Patient / Doctor / Admin]) --> W[Website]
    S[2 x MPU6050] --> E[ESP32]
    E -->|USB serial| B
    W <--> B[FastAPI backend]
    B <--> D[(SQLite)]
    B --> M1[X-ray CNN]
    B --> M2[Risk model]
    B --> M3[Movement classifier]
```

## Workflow

```mermaid
flowchart TD
    A[Register] --> B[Record knee movement]
    B --> C[Screening result and risk level]
    C --> D[Optional X-ray and camera gait]
    D --> E[Report]
    E --> F[Doctor review]
```

## AI and ML Modules

The modules are independent. Their results are shown side by side and are not merged into one model.

| Module | Input | Output | Note |
|---|---|---|---|
| X-ray | Knee radiograph | KL grade 0-4, Grad-CAM | Third-party pretrained model, accuracy not measured by us |
| Risk level | Age, BMI, pain, injury, family history, peak flexion, range of motion, cadence, stride variability | Low / Moderate / Elevated | Random Forest, about 82% on **synthetic** data only |
| Movement classifier | Shank accelerometer and gyroscope | Movement class | Random Forest |
| GaitVision | Side-view walking video | Walking measurements | MediaPipe Pose, 2D estimate |

The risk model is trained on 6,000 synthetic patients whose labels come from written rules. Its accuracy says nothing about real patients.

## Hardware

| Component | Qty | Role |
|---|---|---|
| ESP32 DevKit | 1 | Reads sensors and sends data |
| MPU6050 | 2 | Thigh and shank motion |
| Straps, wires, USB cable | - | Mounting and power |

| Sensor | Address | AD0 | SDA | SCL | VCC |
|---|---|---|---|---|---|
| Thigh | 0x68 | GND | GPIO21 | GPIO22 | 3V3 |
| Shank | 0x69 | 3V3 | GPIO21 | GPIO22 | 3V3 |

Firmware: `firmware/esp32_dual_mpu6050/`. Install the ESP32 board package and the **Adafruit MPU6050** library, then upload from the Arduino IDE. It sends 12 values about 50 times a second over USB serial (115200 baud).

**Pending:** flashing, sensor placement, calibration, live monitor check and angle accuracy against a goniometer.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, Three.js, GSAP |
| Backend | Python, FastAPI, WebSockets, SQLite |
| AI / ML | TensorFlow, scikit-learn, pandas, MediaPipe |
| IoT | ESP32 (Arduino), MPU6050 |

## Pages and Roles

| Page | Purpose |
|---|---|
| `index`, `help` | Home and help |
| `register`, `login` | Accounts |
| `monitor` | Live knee angle |
| `analysis` | Screening, risk level and X-ray |
| `gaitvision` | Camera gait |
| `dashboard`, `patient` | Patient list and record |
| `doctor` | Doctor review |
| `admin` | Accounts and activity log |

## Project Structure

```text
osteocare/
├── *.html            website pages
├── assets/  css/  js/  vendor/
├── backend/
│   ├── app/          API, database, models
│   ├── training/     synthetic data and risk model training
│   ├── tests/
│   └── run.py
├── firmware/         ESP32 sketch
├── tests/            browser tests
└── tools/
```

## Installation

```bash
cd osteocare/backend
pip install -r requirements.txt
python run.py              # open http://127.0.0.1:8000
```

The X-ray model is downloaded on first use and needs internet.

- **Admin:** user name `admin`, password in `backend/admin_password.txt` (created on first start, never commit it).
- **Help assistant:** set `GEMINI_API_KEY` or create `backend/gemini_key.txt` (never commit it).
- **Sensor:** set `ESP_PORT=COM5` (your port) before starting, or `ESP_PORT=demo` for simulated data.

To retrain the risk model:

```bash
python training/make_data.py
python training/train_risk.py
```

## API

With the server running, all routes are listed at `http://127.0.0.1:8000/docs`. Main groups: `/api/auth`, `/api/patients`, `/api/doctor`, `/api/risk`, `/api/live`, `/api/gait`, `/api/xray`, `/api/messages`, `/api/chat`.

## Testing

```bash
cd osteocare/backend
python -m unittest discover -s tests
python tests/check_main_wiring.py
```

66 unit tests and 60 route and permission checks pass. Hardware testing is pending.

## Limitations

- Screening thresholds are placeholders and need clinical review.
- The risk model learns only the synthetic rules.
- X-ray grades must be confirmed by a doctor, and non-X-ray grayscale images may not be rejected.
- Sensor placement and drift affect the knee angle.
- Traffic is not encrypted. Do not expose the server to the internet without HTTPS.

## Roadmap

- [x] Website and backend
- [x] AI modules
- [x] Software testing
- [ ] ESP32 hardware testing
- [ ] Knee angle accuracy study
- [ ] Real, consented data and clinical validation
- [ ] Mobile app, offline sync and cloud deployment

## Team

Vikas, Om, Vedant and Yash

## Credits

- X-ray model: [adrij1041/knee-xray-model](https://huggingface.co/adrij1041/knee-xray-model)
- Movement assessment: [Gayatri-Gahtori/Knee-Movement-Assessment](https://github.com/Gayatri-Gahtori/Knee-Movement-Assessment)
- Libraries in `vendor/` keep their own licences.
- Images labelled AI-generated on the site are not real patients or products.

## Disclaimer

A research and educational prototype for screening support only. If you have knee pain, swelling or difficulty walking, consult a qualified healthcare professional.
