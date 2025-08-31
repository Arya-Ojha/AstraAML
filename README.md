# AML Detection System

A full-stack Anti-Money Laundering (AML) detection system with FastAPI backend and React frontend featuring interactive graph visualization.

## Project Structure

```
AMLmodel/
├── backend/                   # Backend API
│   ├── src/                  # Source code
│   │   ├── api/             # API layer
│   │   │   ├── main.py      # FastAPI application
│   │   │   └── schemas.py   # Pydantic schemas
│   │   ├── models/          # Model handling
│   │   │   └── model_handler.py  # ML model logic
│   │   └── utils/           # Utilities
│   │       └── preprocessing.py  # Data preprocessing
│   ├── data/                # Data files
│   │   └── HI-Small_Trans.csv    # Sample dataset
│   ├── models/              # Trained models
│   │   ├── CIIS_model.joblib     # XGBoost model
│   │   └── CIIS_model.pkl        # Alternative format
│   ├── tests/               # Test files
│   ├── main.py              # Backend entry point
│   └── requirements.txt     # Python dependencies
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── GraphVisualization.tsx  # Sigma.js graph
│   │   │   ├── CSVUpload.tsx           # File upload
│   │   │   └── TransactionForm.tsx     # Single transaction
│   │   ├── utils/           # Utilities
│   │   │   ├── api.ts       # API service
│   │   │   └── graphUtils.ts # Graph helpers
│   │   ├── types/           # TypeScript types
│   │   └── App.tsx          # Main application
│   ├── package.json         # Node dependencies
│   └── .env.example         # Environment template
├── scripts/                   # Utility scripts
├── docs/                      # Documentation
├── notebooks/                 # Jupyter notebooks
└── main.py                    # Root entry point
```

## Quick Start

### Backend Setup
1. **Install Python dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Run the API:**
   ```bash
   python main.py
   ```

### Frontend Setup
1. **Install Node.js dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env if needed (default: http://localhost:8000)
   ```

3. **Start the frontend:**
   ```bash
   npm start
   ```

### Access the Application
- **Frontend**: http://localhost:3000 (React app with interactive graphs)
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Features

### Frontend (React + Sigma.js)
- **Interactive Graph Visualization**: Network analysis with Sigma.js
- **Large CSV File Support**: Handles files up to 100MB with chunked processing
- **Real-time Analysis**: Live transaction risk assessment
- **Modern UI**: Material-UI components with responsive design
- **Three Analysis Modes**:
  - Single transaction form
  - CSV file upload with preview
  - Interactive network visualization

### Backend (FastAPI + XGBoost)
- **ML-Powered Detection**: XGBoost model for AML detection
- **Graph-based Analysis**: Network analysis with risk scores
- **Multiple Input Formats**: JSON API and CSV file upload
- **High Performance**: Optimized for large datasets
- **Comprehensive API**: RESTful endpoints with OpenAPI docs

## API Endpoints

- `GET /` - API information
- `GET /health` - Health check
- `POST /predict/single` - Single transaction prediction
- `POST /predict/batch` - Batch predictions
- `POST /detect` - Graph-based AML detection
- `POST /predict/csv` - CSV file upload

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **XGBoost**: Machine learning model
- **Pandas**: Data processing
- **Pydantic**: Data validation

### Frontend
- **React**: UI framework with TypeScript
- **Sigma.js**: Graph visualization library
- **Material-UI**: Component library
- **Axios**: HTTP client
- **Papa Parse**: CSV processing

## Development

### Project Structure
- **Backend** (`backend/`): Python API with ML model
- **Frontend** (`frontend/`): React application with graph visualization
- **Shared** (`scripts/`, `docs/`): Utilities and documentation

### Testing
```bash
# Backend tests
cd backend && python tests/test_api.py

# Frontend tests
cd frontend && npm test
```
