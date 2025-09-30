## Cyber Shield Mail - Setup and Run Guide

### Prerequisites

* Node.js 18+
* Python 3.11+
* pnpm (recommended) or npm

### Essential Setup Commands

#### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

#### Frontend

```bash
cd frontend
npm install
```

### Run Commands

#### Backend

```bash
cd backend
.venv\Scripts\activate
python -m uvicorn main:app --reload
```

* API at [http://localhost:8000](http://localhost:8000) (docs at /docs)

#### Frontend

```bash
npm dev
```

* App at [http://localhost:8080](http://localhost:8080)
* Set VITE_API_URL in `.env` if backend is not on [http://localhost:8000](http://localhost:8000)

### Optional: Train Model

```bash
cd backend
.venv\Scripts\activate
python -m training.train_model
```

### Testing

```bash
cd backend
pytest
```

### API Endpoints

* GET /health
* POST /api/analyze
* POST /api/analyze/batch
* POST /api/train
* GET /api/model/status
* GET /api/v1/analyze/history
* POST /api/v1/analyze/feedback

### Notes

* If model files are missing, API falls back to rule-based scoring. Run training to enable ML mode.
