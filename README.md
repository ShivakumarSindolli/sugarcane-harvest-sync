# 🌱 Sugarcane Harvest Sync

### AI-Powered Sugarcane Maturity Prediction, Harvest Scheduling and Mill Supply Coordination

<p align="center">
  <strong>Satellite Intelligence • Machine Learning • Harvest Optimization • Geospatial Analytics • Farmer–Mill Coordination</strong>
</p>

<p align="center">
  <a href="https://github.com/ShivakumarSindolli/sugarcane-harvest-sync">GitHub Repository</a> •
  <a href="https://github.com/ShivakumarSindolli">GitHub Profile</a>
</p>

---

## 📌 Overview

Sugar mills depend on a continuous and predictable supply of sugarcane to maintain efficient crushing operations. However, traditional harvesting schedules often rely on manual field inspections, fragmented farmer communication, and estimates of crop readiness.

This can lead to several operational challenges:

- Irregular daily sugarcane supply.
- Harvesting of immature or over-mature crops.
- Uneven distribution of harvesting resources.
- Delays in transportation and mill delivery.
- Long queues at mill weighbridges.
- Inefficient utilization of daily crushing capacity.
- Delayed coordination between farmers and mills.

**Sugarcane Harvest Sync** is an intelligent harvest planning and supply coordination platform designed to connect farmers, sugar mills, harvesting teams, and transportation resources through a unified digital system.

The platform combines Sentinel-2 satellite imagery, NDVI time-series analysis, machine learning-based crop maturity estimation, rainfall information, and capacity-aware scheduling algorithms.

It continuously evaluates registered sugarcane farms, estimates their maturity stages, predicts harvesting readiness, and generates optimized harvest schedules based on crop priority, mill capacity, weather disruptions, transportation availability, and farmer preferences.

The objective is to move sugarcane harvesting from manual, reactive coordination toward a data-driven and continuously updated scheduling process.

## 🎯 Project Objectives

- Monitor sugarcane fields using satellite-derived vegetation information.
- Estimate sugarcane maturity using machine learning.
- Predict the approximate number of days until harvesting readiness.
- Prioritize farms based on crop maturity and waiting time.
- Generate optimized daily harvesting schedules.
- Balance sugarcane supply against mill crushing capacity.
- Coordinate tractors, trucks, and harvesting gangs.
- Account for rainfall and mill operational disruptions.
- Improve transparency between farmers and sugar mills.
- Track harvested quantities, weighbridge records, and farmer payments.

---

## ✨ Key Features

### 1. 🛰️ Satellite-Based Field Monitoring

The platform integrates satellite imagery to monitor agricultural fields and extract vegetation information.

**Data sources:**
- Sentinel-2 Surface Reflectance imagery.
- Google Earth Engine.
- Cloud Score+ for cloud-quality filtering.

The system processes satellite imagery to calculate the Normalized Difference Vegetation Index (NDVI).

\[
NDVI = \frac{NIR-Red}{NIR+Red}
\]

Where:
- NIR = Near Infrared reflectance.
- Red = Red-band reflectance.

NDVI observations are extracted for individual registered farm boundaries and stored as time-series data.

The platform uses this information to analyze crop development and vegetation trends over time.

### 2. 🌾 AI-Based Sugarcane Maturity Estimation

The maturity estimation module combines satellite-derived vegetation features, crop age, rainfall, and sugarcane variety information.

The system classifies each farm into four maturity stages:

| Maturity Stage | Description |
|---|---|
| Not Ready | Crop requires additional growing time |
| Approaching | Crop is approaching harvesting readiness |
| Ready | Crop is suitable for harvesting |
| Over-mature | Crop has exceeded the preferred maturity window |

The model uses:

- HistGradientBoostingClassifier for maturity-stage classification.
- HistGradientBoostingRegressor for estimating days until readiness.

### Model Input Features

| Feature | Description |
|---|---|
| Crop Age | Days since planting |
| NDVI | Latest satellite-derived vegetation index |
| NDVI Slope | Recent vegetation trend |
| Peak NDVI | Time elapsed since peak vegetation |
| Rainfall | Accumulated rainfall over the previous 30 days |
| Month | Observation month |
| Variety | Sugarcane variety encoded as categorical features |

### 3. 📈 Harvest Readiness Prediction

The maturity model generates:

- Predicted maturity stage.
- Prediction confidence.
- Estimated days until readiness.
- Expected harvest start date.
- Estimated harvest end date.
- Expected sugarcane production.
- NDVI growth trend.

The model is trained using historical Brix measurements and corresponding crop features.

If sufficient training data or satellite observations are unavailable, the system uses an age-based maturity estimation fallback.

### 4. 🗓️ Intelligent Harvest Scheduling

The scheduling engine is one of the core components of the platform.

It automatically generates harvesting schedules based on multiple operational constraints.

Scheduling considers:

- Predicted crop maturity.
- Time spent waiting for harvesting.
- Harvesting priority.
- Mill daily crushing capacity.
- Available tractors and trucks.
- Transportation distance.
- Rainfall disruptions.
- Mill maintenance or capacity reductions.
- Farmer acceptance or rejection of proposed dates.

The scheduling engine is designed to balance mill supply requirements with farmer-level harvesting priorities.

### 5. ⚖️ Fairness-Aware Scheduling

The system incorporates a fairness-aware queue to prevent farms from being continuously delayed.

Scheduling priority considers:

- Crop maturity stage.
- Waiting duration.
- Time remaining before the maturity deadline.
- Model confidence.
- Over-maturity risk.

The system also calculates the Gini coefficient of waiting times to monitor the distribution of waiting periods among farmers.

This helps the mill understand whether harvesting opportunities are being distributed unevenly.

### 6. 🚜 Transportation and Fleet Optimization

The platform considers available transportation resources while generating harvest schedules.

Supported resources include:

- Tractors.
- Trucks.
- Vehicle carrying capacities.
- Round-trip transportation distance.
- Loading time.
- Working hours.
- Available fleet capacity.

The system estimates the quantity that can be transported from each farm using the available fleet and operational time constraints.

### 7. 🏭 Mill Supply and Crushing Management

The mill dashboard provides operational visibility into daily harvesting and supply activities.

Features include:

- Daily crushing capacity monitoring.
- Planned sugarcane supply.
- Actual harvested quantity.
- Arrived sugarcane quantity.
- Daily crushing records.
- Fleet utilization.
- Harvesting schedule status.
- Operational disruption management.

The system also accounts for temporary mill capacity reductions.

### 8. 🌧️ Weather-Aware Scheduling

The platform integrates rainfall information through the Open-Meteo API.

Weather data is collected for registered village locations.

The system considers:

- Historical rainfall.
- Short-term rainfall forecasts.
- Village-level weather conditions.
- Rain-related harvesting interruptions.

When rainfall disruptions are recorded, the scheduling engine can recalculate harvesting dates for affected villages.

### 9. 👨‍🌾 Farmer Coordination

The farmer-facing application supports farm registration and harvest coordination.

Features include:

- Farmer profile management.
- Preferred language selection.
- Farm registration.
- Field boundary registration.
- Sugarcane variety information.
- Planting date and irrigation details.
- Predicted crop maturity.
- Harvest schedule visibility.
- Harvest proposals.
- Proposal acceptance or rejection.
- Notifications and alerts.
- Harvest quantity tracking.
- Payment status tracking.

### 10. 📍 Geospatial Field Visualization

The platform stores farm boundaries as GeoJSON and provides map-based field visualization.

The map displays:

- Registered farms.
- Unregistered agricultural fields.
- Farm maturity stages.
- Field-level information.
- Harvest scheduling status.
- Village-level distribution.

The web interface uses Leaflet for interactive map visualization.

### 11. ⚖️ Harvest Quantity and Payment Tracking

The system records sugarcane quantities received at the weighbridge.

It maintains:

- Farm-wise harvested quantities.
- Weighbridge entries.
- Expected production.
- Payment calculations.
- Outstanding payments.
- Payment completion status.

Razorpay integration is included for mill-related membership payments, with payment signature and webhook verification logic.

### 12. 🔔 Real-Time Updates

FastAPI WebSockets provide real-time updates for connected application clients.

Updates cover:

- Farm registration.
- Harvest schedule changes.
- Farmer responses.
- Alerts.
- Mill operational changes.
- Harvesting and supply status.

---

## 🏗️ System Architecture

The platform follows a modular architecture integrating satellite data acquisition, machine learning, scheduling optimization, and operational coordination.

```mermaid
flowchart TD
    A[Satellite and Weather Data] --> B[Data Acquisition]

    B --> C[Sentinel-2 Imagery]
    B --> D[Open-Meteo Rainfall]

    C --> E[Google Earth Engine]
    E --> F[Cloud Filtering and NDVI Extraction]

    F --> G[NDVI Time Series]
    D --> H[Weather Features]

    G --> I[Feature Engineering]
    H --> I

    I --> J[Crop Maturity ML Pipeline]

    J --> K[HistGradientBoosting Classifier]
    J --> L[HistGradientBoosting Regressor]

    K --> M[Maturity Stage]
    L --> N[Days Until Readiness]

    M --> O[Harvest Scheduling Engine]
    N --> O

    P[Farmer and Farm Data] --> O
    Q[Mill Capacity] --> O
    R[Tractors and Trucks] --> O
    S[Weather Disruptions] --> O

    O --> T[Optimized Harvest Schedule]

    T --> U[Farmer Application]
    T --> V[Mill Operations Dashboard]

    U --> W[Farmer Acceptance / Rejection]
    W --> O

    V --> X[Weighbridge and Supply Tracking]
    X --> Y[Payment Management]

    O --> Z[Real-Time Notifications]
```

---

## 🧠 Machine Learning Architecture

The crop maturity estimation pipeline combines satellite-derived features with ground-based Brix measurements.

### Training Workflow

```mermaid
flowchart TD
    A[Historical Farm Records] --> B[Crop Age Calculation]

    C[Sentinel-2 NDVI Time Series] --> D[NDVI Feature Extraction]

    E[Rainfall Data] --> F[Weather Feature Extraction]

    B --> G[Feature Engineering]
    D --> G
    F --> G

    H[Brix Measurements] --> I[Maturity Label Generation]

    G --> J[Training Dataset]
    I --> J

    J --> K[Grouped Train-Test Evaluation]

    K --> L[HistGradientBoostingClassifier]
    K --> M[HistGradientBoostingRegressor]

    L --> N[Maturity Classification]
    M --> O[Days-to-Readiness Estimation]

    N --> P[Model Validation]
    O --> P

    P --> Q[Model Serialization]
    Q --> R[Joblib Model Storage]

    R --> S[Farm-Level Prediction]
```

### Training Methodology

The training dataset combines:

- Registered farm records with Brix measurements.
- Supplementary training farm records.
- Historical NDVI observations.
- Crop age and variety information.
- Historical rainfall information.

Brix measurements are used to generate maturity labels.

The classifier predicts one of four maturity categories, while the regressor estimates the number of days until the Brix-based readiness threshold is reached.

The model uses grouped train-test splitting to reduce leakage between observations belonging to the same farm.

A simple age-only Decision Tree baseline is used to evaluate whether the more comprehensive model provides an improvement.

The trained model is retained only when its validation macro-F1 score is at least as good as the baseline.

---

## 🗓️ Harvest Scheduling and Optimization

The scheduling engine combines crop maturity priority with operational constraints.

### Scheduling Priority

The system considers the following maturity priority:

1. Over-mature
2. Ready
3. Approaching
4. Not ready

It also incorporates waiting duration and the remaining maturity window.

### Scheduling Constraints

| Constraint | Purpose |
|---|---|
| Mill Capacity | Prevents daily supply from exceeding available crushing capacity |
| Crop Maturity | Prioritizes harvest-ready farms |
| Waiting Time | Reduces excessive farmer waiting |
| Tractor Availability | Limits harvesting based on available tractors |
| Truck Availability | Limits transportation capacity |
| Travel Distance | Estimates transport time and vehicle trips |
| Rainfall | Accounts for weather-related disruptions |
| Mill Downtime | Adjusts schedules during operational interruptions |
| Farmer Response | Handles accepted and rejected proposals |

### Transportation Capacity Calculation

The system estimates transport capacity using:

\[
C = (T_r \times P_r) + (T_k \times P_k)
\]

Where:

- \(T_r\) = Number of tractors.
- \(P_r\) = Tractor carrying capacity.
- \(T_k\) = Number of trucks.
- \(P_k\) = Truck carrying capacity.

The actual scheduled quantity is constrained by transportation capacity, harvesting capacity, and remaining estimated crop production.

### Fairness Monitoring

The Gini coefficient is calculated to measure inequality in farmer waiting times.

\[
G = \frac{2\sum_{i=1}^{n}i x_i}{n\sum_{i=1}^{n}x_i}-\frac{n+1}{n}
\]

Where \(x_i\) represents sorted waiting durations.

A lower Gini coefficient indicates a more equal distribution of waiting times.

---

## 🛰️ Satellite Data Processing

The system uses Google Earth Engine to retrieve historical Sentinel-2 vegetation information.

### Data Processing Workflow

1. Retrieve registered farm geometries.
2. Construct an Earth Engine FeatureCollection.
3. Access Sentinel-2 Surface Reflectance Harmonized imagery.
4. Apply Cloud Score+ quality filtering.
5. Calculate NDVI using B8 and B4 bands.
6. Reduce imagery over individual farm boundaries.
7. Extract field-level NDVI values.
8. Store observations with farm identifiers and acquisition dates.
9. Generate NDVI time-series features.

The implementation uses a Cloud Score+ threshold of 0.6 and a 10-metre reduction scale.

The platform periodically refreshes satellite observations when Earth Engine is configured.

### Data Sources

| Data Source | Purpose |
|---|---|
| Sentinel-2 | Vegetation monitoring |
| Google Earth Engine | Satellite processing |
| Cloud Score+ | Cloud-quality filtering |
| Open-Meteo | Historical and forecast rainfall |
| Farm Records | Planting dates, varieties and field boundaries |
| Brix Measurements | Maturity labels and model training |
| GeoJSON | Geospatial field representation |

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| API Server | Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Geospatial Visualization | Leaflet |
| Database | SQLite |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Classification | HistGradientBoostingClassifier |
| Regression | HistGradientBoostingRegressor |
| Model Persistence | Joblib |
| Satellite Data | Sentinel-2 |
| Geospatial Processing | Google Earth Engine |
| Weather API | Open-Meteo |
| Real-Time Communication | WebSockets |
| Payment Integration | Razorpay |
| Testing | Pytest |
| Geospatial Format | GeoJSON |

---

## 📂 Project Structure

```text
sugarcane-harvest-sync/
│
├── app/
│   └── Farmer-facing application
│
├── backend/
│   ├── main.py
│   │   └── FastAPI application and API routes
│   │
│   ├── db.py
│   │   └── SQLite database and schema management
│   │
│   ├── mat.py
│   │   └── Crop maturity ML pipeline
│   │
│   ├── sat.py
│   │   └── Sentinel-2 and NDVI processing
│   │
│   ├── plan.py
│   │   └── Harvest scheduling and optimization
│   │
│   ├── jobs.py
│   │   └── Background jobs and weather updates
│   │
│   ├── pay.py
│   │   └── Payment integration
│   │
│   ├── seed.py
│   │   └── Initial data loading and demo setup
│   │
│   └── requirements.txt
│
├── data/
│   └── Agricultural and geospatial datasets
│
├── notebooks/
│   └── Data exploration and ML experiments
│
├── web/
│   ├── index.html
│   ├── style.css
│   ├── JavaScript application files
│   └── vendor/
│       └── leaflet/
│
├── run.sh
└── .gitignore
```

---

## 🚀 Installation and Setup

### Prerequisites

- Python 3.10+
- Git
- pip
- Google Earth Engine account and project for live satellite processing.
- Groovy-compatible browser is not required; a modern browser is sufficient.

### 1. Clone the Repository

```bash
git clone https://github.com/ShivakumarSindolli/sugarcane-harvest-sync.git

cd sugarcane-harvest-sync
```

### 2. Configure Python Environment

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Google Earth Engine

For live satellite processing:

1. Set up a Google Earth Engine-enabled Google Cloud project.
2. Authenticate using the Earth Engine Python API.
3. Configure the project environment variable.

```bash
export EE_PROJECT=your_google_cloud_project_id
```

On Windows PowerShell:

```powershell
$env:EE_PROJECT="your_google_cloud_project_id"
```

Without Earth Engine configuration, the application can run without live satellite refreshes.

### 5. Start the Backend

From the backend directory:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 5002
```

Alternatively, from the repository root on Linux or macOS:

```bash
chmod +x run.sh
./run.sh
```

The startup script creates a virtual environment if needed, installs dependencies, and starts the FastAPI application.

### 6. Access the Application

| Service | URL |
|---|---|
| Application | http://localhost:5002 |
| API Documentation | http://localhost:5002/docs |
| Alternative API Documentation | http://localhost:5002/redoc |

---

## 🔌 API Overview

The FastAPI backend exposes endpoints for farm management, scheduling, farmer coordination, and mill operations.

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/me` | GET | Current farmer context |
| `/api/cfg` | GET / PUT | Application configuration |
| `/api/mill` | PUT | Update mill configuration |
| `/api/fields` | GET | Retrieve geospatial field data |
| `/api/farms` | GET / POST | Retrieve and register farms |
| `/api/farms/{fid}` | GET / PUT | Retrieve or update farm details |
| `/api/farmer/{fr}` | GET | Farmer dashboard information |
| `/api/alerts` | GET | Retrieve farmer alerts |
| `/api/props/{fid}/calc` | GET | Calculate harvest proposal |
| `/api/props/{fid}` | POST | Submit harvest proposal |
| `/api/props/{pid}/ans` | POST | Accept or reject proposal |
| `/api/plan` | GET | Retrieve harvest schedules |
| `/api/fleet` | GET / PUT | Fleet availability management |
| `/api/desk` | GET | Mill operations dashboard |
| `/api/pause` | POST | Record operational disruption |
| `/api/wb` | POST | Record weighbridge quantity |
| `/api/cpay/{cid}/paid` | POST | Update payment status |
| `/ws` | WebSocket | Real-time updates |

For the complete API specification, visit `/docs` after starting the application.

---

## 🌍 Expected Impact

Sugarcane Harvest Sync aims to improve coordination across the sugarcane supply chain.

**For Farmers**
- Better visibility into harvesting readiness.
- Improved transparency in scheduling.
- Reduced uncertainty around harvest dates.
- Harvest quantity and payment tracking.

**For Sugar Mills**
- More predictable daily sugarcane supply.
- Better utilization of crushing capacity.
- Reduced operational scheduling conflicts.
- Improved transportation coordination.

**For Harvesting Teams**
- Better allocation of tractors and trucks.
- More systematic harvesting assignments.
- Improved planning around weather disruptions.

**For Agricultural Planning**
- Satellite-based field monitoring.
- Data-driven crop maturity estimation.
- Historical crop growth analysis.
- More informed harvest decisions.

---

## 🔮 Future Improvements

- Expand satellite monitoring with additional vegetation indices.
- Integrate Sentinel-1 SAR for cloud-independent observations.
- Incorporate higher-resolution agricultural imagery.
- Improve maturity prediction using larger ground-truth Brix datasets.
- Integrate IoT-based field and weighbridge sensors.
- Introduce advanced vehicle routing optimization.
- Develop dedicated multilingual farmer mobile applications.
- Integrate SMS and WhatsApp Business notifications.
- Expand mill-to-mill supply coordination.
- Improve model validation across different regions and sugarcane varieties.

---

## ⚠️ Important Considerations

- Satellite-derived NDVI is an indirect indicator of crop condition, not a direct measurement of sugarcane maturity.
- Brix measurements provide ground-based maturity information.
- Model predictions depend on training data quality and availability.
- The age-based fallback is an estimate, not a substitute for field inspection.
- Harvest schedules are operational recommendations and may require manual adjustments.
- Actual mill capacity, fleet availability, and weather conditions must be kept up to date.

The system is designed as a decision-support platform, with final harvesting decisions remaining subject to farmer and mill coordination.

---

## 👨‍💻 Author

**Shivakumar Sindolli**

Computer Science & Engineering

- GitHub: [@ShivakumarSindolli](https://github.com/ShivakumarSindolli)
- Portfolio: [Personal Portfolio](https://shivakumarsportfolio.vercel.app/)

---

## ⭐ Support

If you find this project interesting, consider giving the repository a star!

<p align="center">
  <strong>Building a Smarter and More Efficient Sugarcane Supply Chain Through AI 🌱</strong>
</p>
