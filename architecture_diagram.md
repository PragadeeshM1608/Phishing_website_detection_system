# PhishGuard AI - System Architecture

This document provides a high-level overview of the PhishGuard AI system architecture, illustrating the flow of data from URL interception to phishing detection.

## High-Level Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        Extension["Chrome Extension (background.js, popup.js)"]
        Dashboard["Web Dashboard (index.html, dashboard.html)"]
    end

    subgraph "API & Backend Layer (Flask)"
        API["Flask Server (app.py)"]
        PredictEndpoint["/api/predict / /predict"]
        StatsEndpoint["/dashboard"]
    end

    subgraph "Processing Layer"
        FeatureExtractor["Feature Extraction (feature_extraction.py)"]
        WhitelistCheck["Whitelist & Trust Check"]
        LexicalAnalysis["Lexical & Structural Analysis (43 Features)"]
        ContentAnalysis["Deep Page Content Analysis (BS4)"]
        ExternalIntel["External Intel Hooks (Reputation, Age)"]
    end

    subgraph "Intelligence & Model Layer"
        Ensemble["Model Ensemble (Consensus Voting)"]
        RF["Random Forest (97.5% Acc)"]
        XG["XGBoost (96.8% Acc)"]
        LR["Logistic Regression"]
        SVM["SVM"]
        DT["Decision Tree"]
    end

    subgraph "Data & Storage Layer"
        ModelFiles[".pkl Model Files"]
        ScanHistory["scans_history.json"]
        UserReports["user_reports.json"]
        Metadata["models_metadata.json"]
    end

    %% Flow: Extension to API
    Extension -- "POST URL (JSON)" --> PredictEndpoint
    Dashboard -- "POST URL (Form)" --> PredictEndpoint

    %% Flow: API to Processing
    PredictEndpoint --> FeatureExtractor
    FeatureExtractor --> WhitelistCheck
    FeatureExtractor --> LexicalAnalysis
    FeatureExtractor --> ContentAnalysis
    FeatureExtractor --> ExternalIntel

    %% Flow: Processing to Intelligence
    LexicalAnalysis --> Ensemble
    ContentAnalysis --> Ensemble
    ExternalIntel --> Ensemble

    %% Flow: Intelligence to Storage/Results
    Ensemble --> RF
    Ensemble --> XG
    Ensemble --> LR
    Ensemble --> SVM
    Ensemble --> DT
    
    RF & XG & LR & SVM & DT -- "Consensus Vote" --> FinalResult["Detection Result & Confidence"]
    
    FinalResult --> ScanHistory
    FinalResult -- "Response" --> API
    API -- "Display Results" --> Extension
    API -- "Render output.html" --> Dashboard

    %% Flow: Stats
    StatsEndpoint --> ScanHistory
    StatsEndpoint --> Metadata
    ScanHistory & Metadata --> Dashboard
```

## Component Breakdown

### 1. User Interface Layer
- **Chrome Extension**: Real-time URL monitoring and instant feedback via popups.
- **Web Dashboard**: Direct URL scanning and historical analytics.

### 2. API & Backend Layer (Flask)
- Orchestrates the flow between UI requests and the ML engine.
- Manages scan logging and user feedback reporting.

### 3. Processing Layer (The "Brain")
- **Feature Extraction**: Converts raw URLs into 43 numerical features (entropy, length, special characters).
- **Deep Scan**: Uses BeautifulSoup to analyze HTML for login forms, password inputs, and iframes.
- **Reputation**: Checks domain age and global blacklists.

### 4. Intelligence Layer
- **Ensemble Voting**: Uses a majority-vote mechanism across 5 different ML models to reduce false positives and improve reliability.

### 5. Data Layer
- **Persistence**: Stores result history and user reports for continuous improvement and analytics.
