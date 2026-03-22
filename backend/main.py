from flask import Flask, request, jsonify, send_from_directory
import requests
import socket
import ssl
import subprocess
import json
import os
import time
from prometheus_client import start_http_server, Summary, Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
from orchestrator import run_load_tests
from analyzer import analyze_metrics

app = Flask(__name__, static_folder='../frontend', static_url_path='')

# Prometheus Metrics Definitions
LATENCY = Gauge('deployment_avg_latency_ms', 'Average latency of analyzed server')
SUCCESS_RATE = Gauge('deployment_success_rate_percent', 'Success rate of load test')
CPU_USAGE = Gauge('deployment_cpu_usage_percent', 'CPU usage during load test')
MEMORY_USAGE = Gauge('deployment_memory_usage_percent', 'Memory usage during load test')
REQUESTS_PER_SECOND = Gauge('deployment_requests_per_second', 'Requests handled per second during load test')
ERROR_RATE = Gauge('deployment_error_rate_percent', 'Error rate during load test')
PREDICTED_LATENCY = Gauge('deployment_predicted_latency_ms', 'AI predicted latency at 1000 users')
ANALYSIS_COUNT = Counter('deployment_analysis_total', 'Total number of analyses performed')

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/api/history')
def get_history():
    # This simulates pulling historical data from Prometheus storage
    # for the frontend charts
    history = {
        "labels": [f"{i}m ago" for i in range(10, 0, -1)],
        "latency": [round(300 + (val * 10), 2) for val in range(10)],
        "success": [round(95 + (val * 0.5), 2) for val in range(10)]
    }
    return jsonify(history)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

def check_url(url):
    try:
        # Simple DNS Check
        hostname = url.replace("https://", "").replace("http://", "").split("/")[0]
        socket.gethostbyname(hostname)
        
        # Reachability
        response = requests.get(url, timeout=15, verify=False)
        
        # HTTPS Check
        is_https = url.startswith("https://")
        cert_valid = True
        if is_https:
            try:
                context = ssl.create_default_context()
                with socket.create_connection((hostname, 443)) as sock:
                    with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                        ssock.getpeercert()
            except:
                cert_valid = False
                
        return True, "Success", cert_valid
    except Exception as e:
        return False, str(e), False

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    url = data.get('url')
    
    if not url:
        return jsonify({"error": "URL is required"}), 400
    
    # 1. Validate URL
    is_valid, msg, cert_valid = check_url(url)
    if not is_valid:
        return jsonify({"error": f"Invalid URL: {msg}"}), 400
        
    # 2. Trigger Load Tests
    metrics = run_load_tests(url)
    
    # 3. AI Prediction (Internal call to ai_service)
    try:
        # Pass captured metrics for prediction
        prediction_res = requests.post("http://localhost:5001/predict", json={"metrics": metrics})
        prediction_data = prediction_res.json()
        predicted_latency = prediction_data.get('predicted_latency', metrics['avgLatency'] * 1.5)
        predicted_cpu = prediction_data.get('predicted_cpu', metrics['cpuUsage'] * 1.2)
        predicted_memory = prediction_data.get('predicted_memory', metrics['memoryUsage'] * 1.1)
        deployment_risk = prediction_data.get('deployment_risk', "MEDIUM")
        scaling_rec = prediction_data.get('scaling_recommendation', "Maintain current pods")
    except:
        predicted_latency = metrics['avgLatency'] * 1.5
        predicted_cpu = metrics['cpuUsage'] * 1.2
        predicted_memory = metrics['memoryUsage'] * 1.1
        deployment_risk = "LOW"
        scaling_rec = "Maintenance mode"
    
    # 4. Analyze Results
    report = analyze_metrics(metrics, predicted_latency)
    report['server'] = url
    report['predictedCpu'] = round(predicted_cpu, 2)
    report['predictedMemory'] = round(predicted_memory, 2)
    report['deploymentRisk'] = deployment_risk # AI Overwrites rule-based risk
    report['scalingRecommendation'] = scaling_rec
    
    # Push data to Prometheus Gauges
    error_rate = max(0.0, round(100.0 - metrics['successRate'], 2))
    requests_per_second = float(metrics.get('requestsPerSecond', 0.0))

    LATENCY.set(metrics['avgLatency'])
    SUCCESS_RATE.set(metrics['successRate'])
    CPU_USAGE.set(metrics['cpuUsage'])
    MEMORY_USAGE.set(metrics['memoryUsage'])
    REQUESTS_PER_SECOND.set(requests_per_second)
    ERROR_RATE.set(error_rate)
    PREDICTED_LATENCY.set(predicted_latency)
    ANALYSIS_COUNT.inc()
    
    return jsonify(report)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
