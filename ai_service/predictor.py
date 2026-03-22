from flask import Flask, request, jsonify
import pickle
import numpy as np
import requests

app = Flask(__name__)

# Load Pre-trained Random Forest Models
MODELS_PATH = 'ai_service/models'
try:
    with open(f'{MODELS_PATH}/cpu_model.pkl', 'rb') as f:
        cpu_model = pickle.load(f)
    with open(f'{MODELS_PATH}/latency_model.pkl', 'rb') as f:
        latency_model = pickle.load(f)
    with open(f'{MODELS_PATH}/mem_model.pkl', 'rb') as f:
        mem_model = pickle.load(f)
    with open(f'{MODELS_PATH}/risk_model.pkl', 'rb') as f:
        risk_model = pickle.load(f)
    print("AI Models Loaded Successfully")
except Exception as e:
    print(f"Error loading models: {e}")
    cpu_model = latency_model = mem_model = risk_model = None

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    metrics = data.get('metrics')
    
    if not metrics:
        return jsonify({"error": "Metrics required"}), 400
        
    # Attempt to fetch real historical data from Prometheus to improve forecast
    try:
        # We query Prometheus for the average CPU, Memory, and Latency usage over the last 5 minutes
        prom_url = "http://localhost:9090/api/v1/query"
        
        # CPU History
        cpu_q = {'query': 'avg_over_time(deployment_cpu_usage_percent[5m])'}
        res_cpu = requests.get(prom_url, params=cpu_q, timeout=2).json()
        prom_cpu = float(res_cpu['data']['result'][0]['value'][1]) if res_cpu['data']['result'] else metrics.get('cpuUsage', 40)

        # Memory History
        mem_q = {'query': 'avg_over_time(deployment_memory_usage_percent[5m])'}
        res_mem = requests.get(prom_url, params=mem_q, timeout=2).json()
        # Fallback if specific memory metric isn't in Prometheus yet
        prom_mem = float(res_mem['data']['result'][0]['value'][1]) if res_mem['data']['result'] else metrics.get('memoryUsage', 30)

        # Latency History
        lat_q = {'query': 'avg_over_time(deployment_avg_latency_ms[5m])'}
        res_lat = requests.get(prom_url, params=lat_q, timeout=2).json()
        prom_lat = float(res_lat['data']['result'][0]['value'][1]) if res_lat['data']['result'] else metrics.get('avgLatency', 200)

        print(f"Enriched AI forecast: CPU:{prom_cpu}%, Mem:{prom_mem}%, Latency:{prom_lat}ms")
    except Exception as e:
        print(f"Prometheus enrichment skipped: {e}")
        prom_cpu = metrics.get('cpuUsage', 40)
        prom_mem = metrics.get('memoryUsage', 30)
        prom_lat = metrics.get('avgLatency', 200)

    # Prepare input for Random Forest using combined historical data
    # Features: [cpu_utilization, memory_usage, network_latency, code_diff_size, files_changed]
    features = np.array([[
        prom_cpu, 
        prom_mem,
        prom_lat,
        metrics.get('fileDiff', 100),
        metrics.get('filesChanged', 5)
    ]])

    if cpu_model and latency_model and mem_model and risk_model:
        predicted_cpu = cpu_model.predict(features)[0]
        predicted_latency = latency_model.predict(features)[0]
        predicted_memory = mem_model.predict(features)[0]
        risk_binary = risk_model.predict(features)[0]
        risk_level = "HIGH" if (risk_binary == 1 or predicted_latency > 800) else "MEDIUM" if predicted_latency > 400 else "LOW"
    else:
        # Fallback to mock logic if models are not loaded
        predicted_cpu = metrics.get('cpuUsage', 40) * 1.2
        predicted_latency = metrics.get('avgLatency', 200) * 1.5
        predicted_memory = metrics.get('memoryUsage', 30) * 1.1
        risk_level = "LOW"

    # Scaling recommendation engine
    scaling_recommendation = "Maintain current pods"
    if predicted_cpu > 80:
        scaling_recommendation = "Scale Up: Add 2 replicas"
    elif predicted_cpu > 65:
        scaling_recommendation = "Monitor Closely: Consider adding 1 replica"

    return jsonify({
        "predicted_cpu": round(predicted_cpu, 2),
        "predicted_latency": round(predicted_latency, 2),
        "predicted_memory": round(predicted_memory, 2),
        "deployment_risk": risk_level,
        "scaling_recommendation": scaling_recommendation
    })

if __name__ == '__main__':
    app.run(port=5001, debug=True)
