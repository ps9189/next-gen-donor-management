
# LifeLink – System Architecture

## 1. Overview

LifeLink uses a modular web application architecture
that integrates frontend interfaces, backend services,
database management and artificial intelligence modules.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Donor] --> D[Web Interface]
    B[Recipient] --> D
    C[Administrator] --> D

    D --> E[Flask Application]

    E --> F[Authentication]
    E --> G[Donor Management]
    E --> H[Blood Requests]
    E --> I[Admin Module]
    E --> J[AI Assistant]

    F --> K[(SQLite Database)]
    G --> K
    H --> K
    I --> K

    H --> L[Smart Donor Matching]
    L --> K

    I --> M[Data Analytics]
    M --> K

    I --> N[ML Demand Prediction]
    N --> O[Random Forest Model]
    P[Synthetic Dataset] --> Q[Model Training]
    Q --> O

    J --> R[TF-IDF Vectorization]
    R --> S[Logistic Regression]
    S --> T[Informational Response]
```

## 3. Presentation Layer

The presentation layer provides interfaces for:

- Registration
- Login
- Donor dashboard
- Recipient dashboard
- Administrator dashboard
- Data analytics
- Machine learning prediction
- AI chatbot

Technologies: HTML, CSS and JavaScript.

## 4. Application Layer

The Flask backend manages:

- HTTP requests and responses
- Authentication and authorization
- Profile management
- Donor availability
- Blood request processing
- Administrator operations
- Database communication

## 5. Database Layer

SQLite stores application records.

### Users Table

- User ID
- Name
- Email
- Hashed password
- Role
- Blood group
- City
- Availability

### Blood Requests Table

- Request ID
- Requester ID
- Patient name
- Blood group
- Units
- Hospital
- City
- Urgency
- Notes
- Status
- Creation date

## 6. Smart Matching Algorithm

The matching algorithm assigns scores based on:

| Criteria | Score |
|----------|-------|
| Exact blood group match | 50 |
| Same city | 30 |
| Available donor | 20 |
| Maximum score | 100 |

Only available donors with the same self-reported
blood group are included in the search results.

This is a demonstration matching algorithm and does
not verify medical compatibility.

## 7. Machine Learning Architecture

Synthetic Dataset
    -> Data Preprocessing
    -> Feature Encoding
    -> Random Forest Training
    -> Model Evaluation
    -> Saved Model
    -> Demand Prediction

## 8. NLP Architecture

User Question
    -> TF-IDF Vectorization
    -> Intent Classification
    -> Confidence Evaluation
    -> Predefined Response

## 9. Security Architecture

- Password hashing
- Session management
- Role-based access control
- Form CSRF protection
- Input validation
- Environment variables

## 10. Limitations

- Synthetic training dataset
- Self-reported donor information
- No medical compatibility verification
- No real emergency response integration
- Additional production security required
