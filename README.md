# AI-Powered Debt Collection Management System

A complete full-stack application for managing debt collection cases using AI predictions and recommendations.

## 🚀 Features

- **AI-Powered Predictions**: Recovery probability using machine learning
- **Intelligent Prioritization**: Smart case ranking based on multiple factors
- **Action Recommendations**: AI-suggested next best actions
- **Real-time Dashboard**: KPIs and visualizations
- **Case Management**: Create and track collection cases

## 🛠️ Tech Stack

**Backend:**
- Python, Flask, SQLite, SQLAlchemy, Scikit-learn

**Frontend:**
- React, Axios, Chart.js, Tailwind CSS

## 📦 Installation & Setup

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Train the ML model:
```bash
python ml/train_model.py
```

4. Start the Flask server:
```bash
python app.py
```

Backend will run on `http://localhost:5000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Start the React development server:
```bash
npm start
```

Frontend will run on `http://localhost:3000`

## 🎯 Usage

1. **Dashboard**: View KPIs and case statistics
2. **Add Cases**: Create new debt collection cases
3. **AI Predictions**: Automatic recovery probability calculation
4. **Priority Scoring**: Cases ranked by urgency and potential
5. **Action Recommendations**: AI-suggested next steps

## 📊 API Endpoints

### Cases
- `GET /api/cases` - Get all cases
- `POST /api/cases` - Create new case
- `GET /api/cases/{id}` - Get specific case
- `GET /api/cases/stats` - Get dashboard statistics

### AI Services
- `POST /api/predict` - Predict recovery probability
- `POST /api/prioritize` - Calculate priority score
- `POST /api/recommend` - Get action recommendation

## 🤖 AI Models

The system uses Logistic Regression to predict recovery probability based on:
- Debt amount
- Days overdue
- Customer age
- Previous payment history
- Contact attempts

## 📁 Project Structure

```
├── backend/
│   ├── app.py                 # Flask application
│   ├── config.py             # Configuration
│   ├── requirements.txt      # Python dependencies
│   ├── database/
│   │   ├── db.py            # Database connection
│   │   └── models.py        # SQLAlchemy models
│   ├── routes/
│   │   ├── case_routes.py   # Case API endpoints
│   │   └── ai_routes.py     # AI API endpoints
│   ├── services/
│   │   ├── recovery_prediction.py
│   │   ├── prioritization.py
│   │   └── recommendation.py
│   └── ml/
│       ├── train_model.py   # Model training
│       └── model.pkl        # Trained model
└── frontend/
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── App.js
        ├── index.js
        ├── components/
        │   ├── Dashboard.jsx
        │   ├── CaseTable.jsx
        │   ├── CaseForm.jsx
        │   ├── Charts.jsx
        │   └── Navbar.jsx
        ├── services/
        │   └── api.js
        └── styles/
            └── main.css
```

## 🎨 Demo Features

- Professional UI with Tailwind CSS
- Interactive charts and visualizations
- Real-time case creation and updates
- AI-powered insights and recommendations
- Responsive design for all devices

## 🔧 Development

The system is designed to be production-ready with:
- Clean, modular code structure
- Error handling and validation
- RESTful API design
- Responsive frontend
- Scalable architecture

Perfect for hackathons and demonstrations!