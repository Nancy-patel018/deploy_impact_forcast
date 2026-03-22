def analyze_metrics(metrics, predicted_latency):
    avg_latency = metrics.get('avgLatency', 0)
    success_rate = metrics.get('successRate', 0)
    cpu_usage = metrics.get('cpuUsage', 0)
    memory_usage = metrics.get('memoryUsage', 0)
    
    risk = "Low"
    if avg_latency > 1000 or success_rate < 80:
        risk = "Critical"
    elif avg_latency > 500 or success_rate < 95 or cpu_usage > 85:
        risk = "High"
    elif avg_latency > 300 or success_rate < 99 or cpu_usage > 70:
        risk = "Medium"
        
    return {
        "avgLatency": avg_latency,
        "successRate": success_rate,
        "cpuUsage": cpu_usage,
        "memoryUsage": memory_usage,
        "predictedLatency": round(predicted_latency, 2),
        "deploymentRisk": risk
    }
