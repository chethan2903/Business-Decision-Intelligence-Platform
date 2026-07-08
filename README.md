# Business Decision Intelligence Platform (BDIP)

An AI-powered business analytics platform to upload datasets, clean data, visualize dashboards, and generate ML predictions.

## Features
- **User Authentication**: Role-based access control.
- **Dataset Management**: Upload and manage CSV/Excel datasets.
- **Data Cleaning**: Automated cleaning pipeline using Pandas.
- **Dashboard**: Interactive data visualizations with Chart.js.
- **ML Engine**: Scikit-learn and XGBoost pipelines for regression, classification, clustering, and anomaly detection.
- **AI Insights**: Chat interface and intelligent data summaries.

## Local Setup (Windows)

1. Create a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run migrations:
   ```bash
   python manage.py migrate
   ```
4. Run server:
   ```bash
   python manage.py runserver
   ```

## Docker Deployment

To run the full stack (Django, Redis, Celery) via Docker Compose:

```bash
docker-compose up --build
```
