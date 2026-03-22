# Deployment Impact Forecast Platform

A system for automating load testing, system monitoring, and performance analysis.

## Architecture

- **Frontend:** HTML/JS Dashboard for user input and reporting.
- **Backend:** Python Flask API that orchestrates load testing.
- **AI Service:** Python Flask microservice using scikit-learn for latency prediction.
- **Monitoring:** Prometheus scrapes metrics from the backend/AI-service, and Grafana visualizes results.
- **Load Testing:** Integrated support for k6, JMeter, and Locust.

## Prerequisites

1.  **Python 3.8+**
2.  **k6:** `choco install k6` or download from k6.io
3.  **Prometheus & Grafana:** Download and run from their official websites.

## Setup Instructions

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

2.  Start the AI Prediction service:
    ```bash
    python ai_service/predictor.py
    ```

3.  Start the main backend:
    ```bash
    python backend/main.py
    ```

4.  Configure Prometheus:
    In your `prometheus.yml`, ensure the scrape target for `deployment-impact-forecast` points to `localhost:5000` and `localhost:5001`.

5.  Open `frontend/index.html` in your browser.

## How it Works

1.  **URL Validation:** Backend performs DNS checks, reachability tests, and SSL certificate validation.
2.  **Orchestration:** Backend triggers load testing scripts using child processes (k6, Locust).
3.  **Metrics Collection:** Prometheus scrapes the backend as it runs the tests.
4.  **AI Analysis:** The AI service uses linear regression to predict how the server will perform under higher loads (e.g., 1000 concurrent users).
5.  **Risk Analysis:** A rule-based engine categorizes deployment risk from **Low** to **Critical** based on latency, success rates, and resource utilization.
