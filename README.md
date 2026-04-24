# 📈 StockZen — AI-Powered Stock Price Prediction Platform

An intelligent full-stack web application that predicts next-day stock prices for **11 major Indian BSE-listed companies** using **XGBoost machine learning models**, real-time market data, and news sentiment analysis.

![Tech Stack](https://img.shields.io/badge/React-19-blue?logo=react)
![Tech Stack](https://img.shields.io/badge/Node.js-Express-green?logo=node.js)
![Tech Stack](https://img.shields.io/badge/Python-Flask-yellow?logo=python)
![Tech Stack](https://img.shields.io/badge/MongoDB-Atlas-brightgreen?logo=mongodb)
![Tech Stack](https://img.shields.io/badge/ML-XGBoost-orange)

---

## ✨ Features

- **AI Stock Predictions** — XGBoost regression models trained on 10 years of BSE historical data with 24-feature vectors
- **Real-Time Dashboard** — Live prices for 11 stocks with sparkline charts, auto-refresh every 60 seconds
- **Sentiment Analysis** — Real-time news sentiment scoring from Tradient API integrated into predictions
- **Technical Indicators** — RSI, EMA, MACD computed and used as ML features
- **Interactive Charts** — Detailed price charts and volume analysis using Recharts
- **Authentication** — JWT-based auth with Google OAuth 2.0 and email OTP verification
- **Subscription System** — Free/Premium plan management with payment processing
- **Smart Caching** — 60-second TTL in-memory cache with in-flight request deduplication

## 🏢 Companies Tracked

| Company | Sector |
|---------|--------|
| Reliance Industries | Energy |
| TCS | IT |
| Infosys | IT |
| Wipro | IT |
| HDFC Bank | Banking |
| ICICI Bank | Banking |
| State Bank of India | Banking |
| ITC Limited | FMCG |
| Adani Enterprises | Infrastructure |
| Bharti Airtel | Telecom |
| Tata Motors | Automobile |

## 🛠️ Tech Stack

### Frontend
- **React 19** — Single Page Application (SPA)
- **React Router** — Client-side routing
- **Recharts** — Interactive data visualization
- **Axios** — HTTP client with JWT interceptors
- **React Icons** — UI icons

### Backend
- **Node.js + Express 5** — REST API server
- **MongoDB + Mongoose** — Database with ODM
- **Passport.js** — Google OAuth 2.0 authentication
- **JWT** — Token-based authorization
- **Yahoo Finance / Finnhub** — Live market data (with cascading fallback)

### ML Engine
- **Python Flask** — ML inference API
- **XGBoost** — Gradient-boosted tree regression models
- **scikit-learn** — Data preprocessing (StandardScaler)
- **yfinance** — Historical market data fetching
- **pandas / numpy** — Data processing and feature engineering

### External APIs
- **Yahoo Finance** — Live & historical OHLCV stock data
- **Tradient API** — Indian market news with sentiment labels
- **Finnhub** — Fallback stock quote provider
- **Google OAuth** — Social authentication

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   React SPA     │────▶│  Node.js/Express │────▶│  Python Flask   │
│   (Port 3000)   │◀────│  (Port 5000)     │◀────│  (Port 5001)    │
└─────────────────┘     └──────┬───────────┘     └────────┬────────┘
                               │                          │
                    ┌──────────▼──────────┐    ┌──────────▼────────┐
                    │  MongoDB Atlas      │    │  XGBoost Models   │
                    │  (Cloud Database)   │    │  (.pkl files)     │
                    └─────────────────────┘    └───────────────────┘
```

## 📁 Project Structure

```
Implementation/
├── Backend/                  # Node.js Express API
│   ├── config/               # Database configuration
│   ├── middleware/            # JWT auth middleware
│   ├── models/               # Mongoose schemas (User, Subscription, Stock)
│   ├── routes/               # API routes (stocks, predictions, auth, payments)
│   ├── services/             # External API integrations (Yahoo, Finnhub)
│   └── server.js             # Express app entry point
│
├── frontend/                 # React SPA
│   ├── public/               # Static assets
│   └── src/                  # React source code
│       ├── components/       # Page components (Dashboard, CompanyPage, etc.)
│       ├── contexts/         # Auth & Theme context providers
│       └── services/         # API client (Axios) & data services
│
├── ml-model/                 # Python ML Engine
│   ├── app.py                # Flask API server
│   ├── predict.py            # Feature engineering & inference logic
│   ├── train_all_models.py   # Model training script (11 companies)
│   └── results/              # Training result visualizations
│
├── model/                    # Trained ML Models
│   ├── *_model.pkl           # XGBoost models (11 companies)
│   ├── *_scaler.pkl          # StandardScaler objects
│   └── *_metrics.json        # Training evaluation metrics
│
└── Dataset/                  # Historical stock data
```

## 🚀 Getting Started

### Prerequisites

- **Node.js** (v18+)
- **Python** (3.9+)
- **MongoDB Atlas** account (or local MongoDB)
- API keys for: Yahoo Finance, Tradient, Finnhub, Google OAuth

### 1. Clone the Repository

```bash
git clone https://github.com/Bhavik012/Stock-Market-Prediction.git
cd Stock-Market-Prediction/Implementation
```

### 2. Backend Setup

```bash
cd Backend
npm install
```

Create a `.env` file in the `Backend/` directory:

```env
PORT=5000
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
FINNHUB_API_KEY=your_finnhub_key
TRADIENT_API_KEY=your_tradient_key
```

Start the backend:

```bash
npm start
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

Create a `.env` file in the `frontend/` directory:

```env
REACT_APP_API_URL=http://localhost:5000/api
```

Start the frontend:

```bash
npm start
```

### 4. ML Engine Setup

```bash
cd ml-model
pip install flask xgboost scikit-learn yfinance pandas numpy requests
python app.py
```

### 5. Access the Application

Open your browser and navigate to `http://localhost:3000`

## 🧠 ML Model Details

- **Algorithm**: XGBoost Gradient-Boosted Trees
- **Features**: 24-dimensional feature vector (market data, technical indicators, sentiment, lag features, calendar features)
- **Training Data**: 10 years of historical BSE data per company
- **Train/Test Split**: 80/20 chronological (no shuffling — time-series)
- **Evaluation Metrics**: MAE, RMSE, R² Score, Direction Accuracy
- **Target**: R² > 0.90 for all models

## 📄 License

This project is for educational and research purposes.

## 👤 Author

**Bhavik** — [GitHub](https://github.com/Bhavik012)
