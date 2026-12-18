
# 🩸 LifeLink – Next-Gen Donor Management System
## 🌐 Live Website

[Launch LifeLink](https://next-gen-donor-management.onrender.com/)

> Academic demonstration only. Use fictional data.
> The free hosting service may take time to start,
> and database records may reset.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Framework-Flask-black)
![Database](https://img.shields.io/badge/Database-SQLite-blue)
![Machine Learning](https://img.shields.io/badge/ML-Random%20Forest-green)
![NLP](https://img.shields.io/badge/AI-NLP-orange)
![Status](https://img.shields.io/badge/Status-Academic%20Project-red)

## 📌 Project Overview

LifeLink is an intelligent donor management system designed
to demonstrate how web development, artificial intelligence,
machine learning and data analytics can be integrated into
a unified blood donation management platform.

The system connects simulated donors and recipients,
manages blood requests, identifies potential donor matches,
visualizes donation statistics and predicts simulated
future blood demand using machine learning.

## 🎯 Project Objectives

- Digitize donor and recipient management.
- Simplify simulated blood request management.
- Identify donors using blood group and location.
- Provide centralized administrator controls.
- Visualize donor and blood request statistics.
- Demonstrate blood demand prediction using ML.
- Provide an NLP-based informational assistant.

## ✨ Key Features

### User Authentication

- Donor and recipient registration
- Secure password hashing
- Login and logout
- Session management
- Role-based access control

### Donor Management

- Personalized donor dashboard
- Profile management
- Blood group and location information
- Donation availability management
- View active blood requests

### Recipient Management

- Create simulated blood requests
- Specify blood group, city and urgency
- View request history
- Cancel pending requests
- Search for available donors

### Smart Donor Matching

- Exact self-reported blood group filtering
- Location-based matching
- Availability filtering
- Match score calculation
- Ranked donor search results

### Administrator Dashboard

- Centralized management portal
- Registered user management
- Blood request monitoring
- Request status management
- Donor availability administration
- Analytics and ML prediction access

### Data Analytics

- Donor distribution
- Blood group statistics
- Request status visualization
- Donor availability statistics
- Interactive charts

### Machine Learning

- Random Forest Regression
- Synthetic blood demand dataset
- City-based demand prediction
- Blood group-based prediction
- Monthly and annual demand estimates
- MAE, RMSE and R² evaluation metrics

### AI Assistant

- Natural Language Processing
- TF-IDF text vectorization
- Logistic Regression intent classification
- Predefined informational responses
- Interactive chatbot interface
- Emergency-service disclaimer

## 🛠️ Technology Stack

| Category | Technologies |
|----------|-------------|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Database | SQLite, SQLAlchemy |
| Authentication | Flask-Login, Werkzeug |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| NLP | TF-IDF, Logistic Regression |
| Visualization | Chart.js |
| Model Storage | Joblib |
| Configuration | Python-dotenv |
| Testing | Python unittest |
| Version Control | Git, GitHub |
| IDE | Visual Studio Code |

## 🏗️ System Architecture

The application follows a modular architecture:

1. Presentation Layer
   - HTML templates
   - CSS styling
   - JavaScript interactions

2. Application Layer
   - Flask routes
   - Authentication
   - Donor and recipient management
   - Administrator controls

3. Intelligence Layer
   - Smart donor matching
   - Data analytics
   - Random Forest prediction
   - NLP intent classification

4. Database Layer
   - SQLite
   - SQLAlchemy ORM

Detailed documentation:
[System Architecture](docs/ARCHITECTURE.md)

## 📂 Project Structure

```text
next-gen-donor-management/
│
├── app.py
├── models.py
├── admin.py
├── analytics.py
├── matching.py
├── prediction.py
├── chatbot.py
├── chatbot_routes.py
├── create_admin.py
├── generate_dataset.py
├── train_model.py
├── security_check.py
│
├── data/
├── ml/
├── templates/
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── tests/
│   └── test_system.py
│
├── docs/
│   ├── screenshots/
│   ├── ARCHITECTURE.md
│   └── TESTING.md
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ps9189/next-gen-donor-management.git
cd next-gen-donor-management
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Generate a random secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Add the generated value to `.env`:

```env
SECRET_KEY=your_generated_secret_key
```

Never commit the actual `.env` file.

### 6. Generate the synthetic dataset

```bash
python generate_dataset.py
```

### 7. Train the machine learning model

```bash
python train_model.py
```

### 8. Run the application

```bash
python app.py
```

Open the application:

http://127.0.0.1:5000

### 9. Administrator setup

Review the administrator creation script and configure
private administrator credentials before running it.

```bash
python create_admin.py
```

Do not use publicly shared administrator credentials.

## 🤖 Machine Learning Module

The blood demand prediction module uses a Random Forest
Regressor trained on synthetic historical data.

### Input Features

- City
- Blood group
- Month
- Year

### Output

- Estimated monthly demand units
- Estimated annual demand
- Monthly prediction trends

### Evaluation Metrics

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- R² Score

The model uses a chronological training and testing split.
Its results demonstrate performance on synthetic data,
not validated real-world blood demand forecasting.

## 💬 NLP Chatbot

The LifeLink AI Assistant uses:

- Text preprocessing
- TF-IDF vectorization
- Logistic Regression classification
- Intent-based response selection

The chatbot provides predefined informational responses.
It is not a generative large language model or medical advisor.

## 🧪 Testing

Run the automated test suite:

```bash
python tests/test_system.py
```

Run the configuration security checks:

```bash
python security_check.py
```

See [Testing Documentation](docs/TESTING.md).

## 🔐 Security Features

- Hashed password storage
- Role-based authorization
- CSRF protection for implemented HTML forms
- HTTPOnly session cookies
- Environment-based secret configuration
- Input validation
- Restricted administrator registration
- Exclusion of sensitive files from Git

Additional security review and production hardening
are required before any real-world deployment.

## 📸 Screenshots

Application screenshots are stored in:

[docs/screenshots](docs/screenshots/)

## 🔮 Future Enhancements

- Email verification
- Two-factor authentication
- Notification system
- Geographic donor matching
- Real-world validated forecasting datasets
- Multilingual AI assistant
- Mobile application
- Cloud database integration
- Advanced security monitoring

## ⚠️ Disclaimer

LifeLink is an academic demonstration project.

It is not a real blood donation service, medical platform
or emergency response system.

Use fictional donor and patient information only.

Donor matching does not establish medical compatibility
or donation eligibility. Machine learning predictions
are based on synthetic data.

## 👨‍💻 Developer

**Parkesh S**

GitHub: https://github.com/ps9189

## ⭐ Project Purpose

This project demonstrates practical knowledge of full-stack
development, database management, machine learning,
natural language processing, data analytics and
software engineering.

---

## 📸 Application Screenshots

### 🏠 Homepage

![Homepage](docs/screenshots/homepage.png)

### 🔐 Login Page

![Login](docs/screenshots/login.png)

### 🖥️ Administrator Dashboard

![Admin Dashboard](docs/screenshots/admin-dashboard.png)

### 📋 Administrator Records

![Admin Records](docs/screenshots/admin-records.png)

### 🧠 Machine Learning Prediction

![ML Prediction](docs/screenshots/ml-prediction.png)

### 📊 Machine Learning Model Information

![Model Information](docs/screenshots/ml-model-information.png)

### 🤖 AI Assistant

![AI Assistant](docs/screenshots/ai-assistant.png)
