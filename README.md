# X-Ray Dashboard - Multi-Step Decision Process Debugger

An X-Ray system that provides transparency into multi-step algorithmic decision processes, designed for debugging non-deterministic pipelines like LLM workflows, search ranking systems, and approval workflows.

## Overview

This project consists of:
- **X-Ray Library**: A lightweight Python SDK for capturing decision context at each step
- **Backend API**: Django REST API for managing and retrieving X-Ray execution data
- **Frontend Dashboard**: React-based visualization tool for analyzing decision trails
- **Demo Workflows**: Sample multi-step workflows including fraud detection, competitor selection, and approval workflows

## Tech Stack

### Backend
- Django 4.2.7
- Django REST Framework 3.14.0
- Python 3.9+
- CORS Headers for API access

### Frontend
- React 18.2.0
- TypeScript
- Vite
- Tailwind CSS
- Recharts for visualizations
- Axios for API calls

## Prerequisites

- Python 3.9 or higher
- Node.js 16+ and npm
- Git

## Project Structure

```
EqualCollectiveAssignment/
├── backend/
│   ├── xray/              # X-Ray core library
│   ├── api/               # REST API endpoints
│   ├── demo/              # Demo workflows
│   ├── xray_data/         # JSON storage for executions
│   └── manage.py
└── frontend/
    ├── src/
    │   ├── components/    # React components
    │   ├── lib/          # API client & utilities
    │   └── App.tsx
    └── package.json
```

## Backend Setup

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate Virtual Environment

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Start Development Server

```bash
python manage.py runserver
```

The backend API will be available at `http://localhost:8000`

### API Endpoints

- `GET /api/executions/` - List all workflow executions
- `GET /api/executions/{id}/` - Get detailed execution with all steps
- `POST /api/run-workflow/` - Execute a demo workflow

## Frontend Setup

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Start Development Server

```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Two Terminal Windows

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python manage.py runserver
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

## Using the Application

1. **Access the Dashboard**: Open `http://localhost:5173` in your browser

2. **Run a Demo Workflow**: 
   - The dashboard will show existing workflow executions
   - You can run new workflows using :
   ```bash
   python path_to_workflow.py 
   ```
   for example : python backend/demo/approval_workflow.py
   


3. **View Execution Details**:
   - Click on any execution to see the complete decision trail
   - Explore step-by-step breakdowns with inputs, outputs, and reasoning
   - Visualize data transformations and filter results

## Demo Workflows Available

### 1. Fraud Detection Workflow
Multi-stage fraud detection with risk scoring, rule evaluation, and ML prediction

### 2. Competitor Selection
E-commerce competitor analysis with keyword generation, search, filtering, and ranking

### 3. Approval Workflow
Document approval system with validation, role-based approval, and notifications

### 4. ETL Pipeline
Data extraction, transformation, and loading with validation steps

## X-Ray Library Usage

```python
from xray.core import XRay

xray = XRay(workflow_name="my_workflow", description="My decision process")

with xray.step("step_name", description="What this step does") as step:
    step.log_input({"key": "value"})
    
    # Your processing logic
    result = process_data()
    
    step.log_output(result)
    step.add_reasoning("Why this decision was made")

execution_id = xray.end()
```

## Configuration

### Backend Configuration

The Django settings are in `backend/xray_manager/settings.py`. Key configurations:
- Database: SQLite (default)
- CORS: Enabled for `http://localhost:5173`
- Static files: Configured for production

### Frontend Configuration

The Vite config is in `frontend/vite.config.ts`:
- Development server runs on port 5173
- API proxy can be configured if needed

### CORS Issues

If you encounter CORS errors, verify:
1. Backend is running on `http://localhost:8000`
2. Frontend is accessing the correct backend URL
3. CORS settings in `backend/xray_manager/settings.py` include your frontend URL

## Known Limitations

- File-based JSON storage (not suitable for high-volume production use)
- No authentication/authorization
- Limited to single-server deployment
- No real-time updates (requires page refresh)

## Future Improvements

- [ ] PostgreSQL/MongoDB for scalable storage
- [ ] Real-time execution updates via WebSockets
- [ ] User authentication and multi-tenancy
- [ ] Export/import execution data
- [ ] Advanced filtering and search
- [ ] Execution comparison tools
- [ ] Performance metrics and analytics


