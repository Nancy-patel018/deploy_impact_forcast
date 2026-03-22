async function analyzeDeployment() {
    const url = document.getElementById('urlInput').value;
    const analyzeBtn = document.getElementById('analyzeBtn');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');

    if (!url) {
        alert("Please enter a URL!");
        return;
    }

    analyzeBtn.disabled = true;
    loading.style.display = 'block';
    results.style.display = 'none';

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || "Failed to analyze");
        }

        const data = await response.json();
        displayResults(data);
    } catch (e) {
        alert("Error: " + e.message);
    } finally {
        analyzeBtn.disabled = false;
        loading.style.display = 'none';
        results.style.display = 'grid';
    }
}

function displayResults(data) {
    document.getElementById('serverInfo').innerText = "Server: " + data.server;
    document.getElementById('latencyValue').innerText = data.avgLatency;
    document.getElementById('successRate').innerText = data.successRate;
    document.getElementById('cpuValue').innerText = data.cpuUsage;
    document.getElementById('memoryValue').innerText = data.memoryUsage;
    document.getElementById('predictedValue').innerText = data.predictedLatency;
    document.getElementById('forecastCpuValue').innerText = data.predictedCpu || "--";
    document.getElementById('forecastMemValue').innerText = data.predictedMemory || "--";
    document.getElementById('scalingRecValue').innerText = data.scalingRecommendation || "--";
    document.getElementById('riskValue').innerText = data.deploymentRisk;

    const riskCard = document.getElementById('riskCard');
    riskCard.className = 'card risk-card ' + data.deploymentRisk.toLowerCase();
    
    // Update Prometheus Data Charts
    updateCharts();
}

let latencyChart, successChart;

async function updateCharts() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();

        if (latencyChart) latencyChart.destroy();
        if (successChart) successChart.destroy();

        const ctxL = document.getElementById('latencyChart').getContext('2d');
        latencyChart = new Chart(ctxL, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Latency (ms)',
                    data: data.latency,
                    borderColor: '#007bff',
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    fill: true
                }]
            }
        });

        const ctxS = document.getElementById('successChart').getContext('2d');
        successChart = new Chart(ctxS, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Success Rate (%)',
                    data: data.success,
                    borderColor: '#28a745',
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    fill: true
                }]
            }
        });
    } catch (e) {
        console.error("Chart update failed:", e);
    }
}
