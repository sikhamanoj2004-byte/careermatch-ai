# CareerMatch AI

An AI-powered job recommendation and skill-gap analysis platform for students and fresh graduates.

## Technology Stack

- Frontend: React (Vite)
- Backend: Python, FastAPI
- Machine Learning: Scikit-learn
- Database: SQLite

## Project Structure

```text
careermatch-ai/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   └── careermatch.db
├── frontend/
├── .gitignore
└── README.md
```

## How to Run the Project

### 1. Start the Backend

Open a terminal in the project root.

Activate the virtual environment:

```powershell
.\backend\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r backend\requirements.txt
```

Start FastAPI:

```powershell
python -m uvicorn backend.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 2. Start the Frontend

Open another terminal in the project root.

Move into the frontend folder:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start React:

```powershell
npm run dev
```

Frontend URL: http://localhost:5173

## Current Progress

- [x] Project setup
- [x] FastAPI backend initialized
- [x] React frontend initialized
- [x] SQLite database connection configured
- [ ] User registration and login
- [ ] Job recommendation system
- [ ] Skill-gap analysis
- [ ] Dashboard
