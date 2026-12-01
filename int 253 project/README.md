# MineGuard AI — Smart Governance & Statutory Compliance Monitoring System for Coal Mines

An enterprise-grade, AI-powered smart governance, safety, and regulatory compliance monitoring system designed for underground and opencast coal mining operations, built using **Python Django**, **Machine Learning (`scikit-learn`)**, **Computer Vision (`Pillow / NumPy`)**, and **Automated Statutory Reporting (`ReportLab`)**.

The system is strictly aligned with the statutory benchmarks established by the **Directorate General of Mines Safety (DGMS)** under the **Coal Mines Regulations (CMR) 2017**, the **Mines Act, 1952**, and the **Central Pollution Control Board (CPCB)** Environmental Standards.

---

## 🏛️ Statutory Regulatory & Compliance Framework Covered

1. **DGMS Coal Mines Regulations (CMR) 2017**:
   - **Regulation 160**: Inflammable gas ($CH_4$) threshold limits ($\le 0.75\%$ at working faces; immediate electric power disconnection and pit evacuation if $\ge 1.25\%$).
   - **Regulation 153**: Minimum mechanical ventilation velocity ($\ge 0.5 \text{ m/s}$) and Oxygen ($O_2 \ge 19.5\%$) life-support standards.
   - **Regulation 142**: Systematic Support Rules (SSR) for strata control, hydraulic roof support load ($\ge 150 \text{ bar}$), and micro-seismic peak particle velocity (PPV) limits.
   - **Regulation 138**: Spontaneous heating and subterranean coal seam fire prevention using continuous Carbon Monoxide ($CO$) monitoring and Graham's Ratio.
   - **Regulation 194**: Mandatory Personal Protective Equipment (PPE) compliance (Hard Hat, Hi-Vis Vest, Steel-toed Boots, Particulate Respirator Mask).
2. **Indian Mines Act, 1952 (Section 22)**:
   - Statutory stop-work orders, evacuation procedures, and Form IV-A incident accident reporting.
3. **Mines Rules, 1955**:
   - 5-Year mandatory **Periodic Medical Examination (PME)** for coal workers (dust pneumoconiosis and audiometry screening) and Vocational Training Centre (VTC) certificates.
4. **CPCB / MoEFCC Environmental Standards**:
   - 24-hour respirable coal dust ($PM_{10} \le 100\ \mu g/m^3$, $PM_{2.5} \le 60\ \mu g/m^3$).
   - Mine effluent water discharge compliance ($pH: 6.5 - 8.5$, $TSS \le 100\ mg/L$).
   - Overburden (OB) dump bio-reclamation and afforestation tracking.

---

## 🚀 Core Pillars & Architectural Capabilities

### 1. Real-Time Multi-Gas IoT Telemetry Console (`governance/telemetry_live.html`)
- Continuous live stream of 12 distinct atmospheric and geotechnical telemetry sensors across multiple shafts, inclines, and seams:
  - **Methane ($CH_4$)**, **Carbon Monoxide ($CO$)**, **Oxygen ($O_2$)**, **Air Velocity ($m/s$)**, **Ambient Temp ($^\circ C$)**, **Humidity (%)**, **Dust ($PM_{2.5}$ & $PM_{10}$)**, **Noise ($dBA$)**, **Micro-seismic Strata Vibration ($mm/s$)**, and **Hydraulic Roof Pressure ($bar$)**.
- Dynamic AJAX live polling every 3 seconds with animated digital gauge transitions.
- Integrated **Scenario Injector Bar** to simulate:
  - Nominal Safe Operating Conditions
  - Methane Gas Surge (CMR-160 trigger)
  - Ventilation Booster Fan Failure
  - Micro-Seismic Strata Burst / Impending Roof Collapse
  - Goaf Spontaneous Combustion (CO / Graham's Ratio spike)

### 2. AI Predictive Hazard & Flammability Engine (`governance/ai_engine.py`)
- **Machine Learning Hazard Regressor & Classifier**: Gradient Boosting / Random Forest models trained on coal mine telemetry that output a composite 0-100% Hazard Index and alert category (`SAFE`, `ELEVATED`, `HIGH_RISK`, `CRITICAL_EVACUATION`).
- **Coward's Flammability Triangle Algorithm**: Computes explosive gas mixtures ($CH_4 - O_2 - N_2$) to detect if the mine atmosphere is inside the USBM explosive limits.
- **Graham's Ratio Calculator**:
  $$\text{Graham's Ratio } (G) = \frac{100 \times [CO \%]}{(0.265 \times [N_2 \%]) - [O_2 \%]}$$
  Identifies early subsurface coal heating weeks before open smoke or flame erupts.
- **Interactive AI Hazard Lab (`/ai-predict/`)**: Real-time slider workbench for safety engineers to test what-if scenarios and receive instant multi-hazard probability breakdowns.

### 3. AI Computer Vision PPE & Restricted Zone Inspector (`governance/ai_vision.html`)
- Automated computer vision detection of underground mining safety equipment:
  - Safety Helmets / Hard Hats
  - Fluorescent High-Visibility Reflective Vests
  - Steel-Toed Protective Boots
  - Dust Filtration Respirator Masks
- Renders annotated bounding boxes (Green for compliant gear, Flashing Red for missing gear).
- Automatically creates statutory violation tickets under **DGMS CMR-2017 R-194** when missing PPE is detected.
- Includes a 1-click **"Scan Simulated Underground CCTV"** tool for instant live demonstrations without requiring manual camera image uploads.

### 4. Statutory Violations & CAPA (Corrective and Preventive Action) Management (`governance/compliance_violations.html`)
- Violation ticket workflow (`DETECTED` $\rightarrow$ `ACKNOWLEDGED` $\rightarrow$ `CAPA_ASSIGNED` $\rightarrow$ `REMEDIATION_SUBMITTED` $\rightarrow$ `VERIFIED_CLOSED`).
- Penalty assessments in INR, assigned safety officers, and remediation evidence tracking.
- Filtering by severity (`Low`, `Medium`, `High`, `Critical Stop-Work`) and mine site.

### 5. Official DGMS Audit Management & ReportLab PDF Generator (`governance/statutory_audits.html`)
- Logs official DGMS statutory safety inspections with lead auditor designations and compliance scores.
- Computes multi-pillar **Mine Statutory Governance Score (MSGS 0-100%)** and awards Grade A, B, C, or D ratings.
- One-click **Download Official DGMS Statutory Compliance Certificate (PDF)** generated via `reportlab` with official Indian Government / DGMS headers, audit scorecards, violation logs, and digital inspector certification seals.

### 6. Emergency Incident & Pit Evacuation Command Center (`governance/emergency_incidents.html`)
- Real-time emergency evacuation broadcast center.
- Simulates automated acoustic siren alerts, emergency fan speed boost (1,850 RPM), electrical circuit trips, and DGMS incident dispatch.
- **Web Audio Industrial Dual-Tone Siren**: Real audio alarm synthesizer using the browser `AudioContext` with live play/mute toggle.
- **DGMS Form IV-A Export**: One-click generation of the statutory *Notice of Accident or Dangerous Occurrence* PDF prescribed under CMR 2017 Regulation 8 and Section 23 of Mines Act 1952.
- Manual emergency SOS trigger for shift overmen and sirdars.
- Form IV statutory incident archive.

### 7. Interactive 2D Underground Colliery Spatial Map (`governance/mine_map.html`)
- Architectural cross-section of deep seam mining operations:
  - Surface Headframe & Skip Winding Tower
  - Surface Coal Preparation & Silo Plant
  - Vertical Skip Shaft (0m down to -400m)
  - Inclined Haulage Drift & Trackway
  - Active Longwall Shearer Coal Face
  - Return Ventilation District Airway
  - Sealed Goaf Subterranean Area
- Interactive sensor nodes ($S_1 - S_5$) that visually indicate live atmospheric safety levels (Safe Green, Advisory Amber, Flashing Red) with direct click-through telemetry inspection.

### 8. AI Statutory Safety Copilot (`/api/copilot/`)
- Floating autonomous assistant available across all pages.
- Answers queries regarding DGMS Coal Mines Regulations 2017, statutory gas thresholds, roof bolting standards, Graham's fire ratio, and live colliery safety status.
- Includes quick-prompt pills for rapid safety inquiries.

### 9. Worker Health, Biometric Underground Tracking & 5-Year PME Register (`governance/worker_roster.html`)
- Tracks live underground vs surface deployment by worker badge and designation.
- Flags miners overdue for statutory 5-year Periodic Medical Examinations (PME) to prevent dust pneumoconiosis.
- Tracks Vocational Training Centre (VTC) safety refresher certificate validity dates.

### 10. ESG Environmental Governance & Ecological Afforestation (`governance/esg_dashboard.html`)
- CPCB effluent treatment plant (ETP) metrics: mine water treated %, discharge pH (6.5-8.5), and total suspended solids (TSS).
- Overburden (OB) dump bio-reclamation hectares and tree sapling plantation targets vs actuals.
- Clean solar energy mix and GHG carbon intensity tracking.

### 11. Statutory Audit & Telemetry CSV Exporters (`/export/telemetry/csv/`, `/export/violations/csv/`)
- One-click CSV export of continuous multi-sensor telemetry readings and historical violation tickets for regulatory filing.

---

## 🛠️ Project Structure

```
int 253 project/
│
├── coalmine_governance/           # Django Project Core Configuration
│   ├── settings.py                # Installed apps, templates, static/media paths
│   ├── urls.py                    # Root URL dispatcher + static/media routing
│   ├── wsgi.py
│   └── asgi.py
│
├── governance/                    # Main Smart Governance & Compliance App
│   ├── models.py                  # 11 statutory models (MineSite, PitZone, IoTTelemetry, etc.)
│   ├── ai_engine.py               # ML Hazard models, Coward Triangle, Graham's Ratio, AI Vision
│   ├── simulator.py               # Real-time IoT Telemetry stream generator & demo seeder
│   ├── reports.py                 # ReportLab official DGMS PDF compliance generator
│   ├── views.py                   # 13 dashboard, telemetry, vision, CAPA, and PDF views
│   ├── urls.py                    # App URL routing
│   ├── admin.py                   # Django admin registration with filters and search
│   ├── context_processors.py      # Global context for active emergencies & open violations
│   └── tests.py                   # 10 comprehensive unit & integration tests
│
├── templates/                     # Modern Tailwind CSS / Chart.js Templates
│   ├── base.html                  # Global layout with emergency pulse banner & navigation
│   └── governance/
│       ├── dashboard.html         # Executive governance dashboard & Chart.js gas graphs
│       ├── telemetry_live.html    # Live 3s polling sensor telemetry console
│       ├── ai_predict.html        # Interactive AI Predictive Hazard & Flammability Lab
│       ├── ai_vision.html         # Computer Vision PPE inspection center
│       ├── compliance_violations.html # Statutory Violations & CAPA update workflow
│       ├── statutory_audits.html  # DGMS audit registry & PDF certificate download
│       ├── emergency_incidents.html # Emergency SOS & Evacuation Command Center
│       ├── worker_roster.html     # Worker safety, biometric tracking & PME records
│       ├── esg_dashboard.html     # ESG environmental compliance & afforestation
│       ├── mine_detail.html       # Individual colliery deep-dive profile
│       └── login.html             # User authentication portal
│
├── static/                        # CSS, JS, and image assets
├── media/                         # Uploaded images, annotated vision outputs, PDF certificates
├── db.sqlite3                     # Pre-seeded SQLite database
└── manage.py                      # Django CLI management script
```

---

## ⚙️ How to Run the System

### 1. Run the Development Server
```bash
python manage.py runserver
```
Then open your browser at:
```
http://127.0.0.1:8000/
```

### 2. Demo User Credentials
| Role | Username | Password | Access Level |
|---|---|---|---|
| **DGMS Chief Inspector / Superuser** | `admin` | `admin123` | Full access, audit sign-off, Django admin |
| **Colliery Safety Officer** | `safety_officer` | `safety123` | Pit hazard telemetry, CAPA updates, PPE audits |

> You can also access the Django Admin portal at: `http://127.0.0.1:8000/admin/`

### 3. Running the Test Suite
All 10 unit and integration tests can be verified by running:
```bash
python manage.py test
```

### 4. Resetting or Re-seeding Demo Data
To re-seed sample mines, pits, regulations, 24-hour historical telemetry logs, violations, and worker rosters anytime:
- Click the **"Seed Demo Data"** button in the top navigation bar, or
- Visit `http://127.0.0.1:8000/seed-demo/`, or
- Run via terminal:
  ```bash
  python -c "import django, os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coalmine_governance.settings'); django.setup(); from governance.simulator import seed_database; seed_database()"
  ```

---

## 📡 API Endpoints

- `GET /api/telemetry/latest/?zone_id=<ID>`: Returns real-time JSON payload of the latest sensor measurements ($CH_4, CO, O_2$, Velocity, Temp, Dust, Vibration, Roof Pressure) and AI hazard diagnostics for dynamic dashboard integrations.
- `GET /audits/<audit_id>/pdf/`: Generates and streams the official DGMS Statutory Compliance Audit Certificate PDF.

