param(
  [string]$Mode = "docker"
)

if ($Mode -eq "docker") {
  if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "Docker not found. Install Docker Desktop or run with -Mode manual." -ForegroundColor Yellow
    exit 1
  }

  Write-Host "Starting Prometheus + Grafana via Docker Compose..." -ForegroundColor Cyan
  docker compose -f monitoring/docker-compose.yml up -d
  Write-Host "Grafana: http://localhost:3000 (admin/admin)" -ForegroundColor Green
  Write-Host "Prometheus: http://localhost:9090" -ForegroundColor Green
  exit 0
}

Write-Host "Manual mode: start Prometheus and Grafana using your local installs." -ForegroundColor Cyan
Write-Host "Prometheus config file in repo: monitoring/prometheus.yml" -ForegroundColor Cyan
Write-Host "Dashboard JSON in repo: monitoring/grafana_dashboard.json" -ForegroundColor Cyan
