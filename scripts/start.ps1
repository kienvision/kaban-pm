$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")

$Image = "kanban-pm"
$Port = if ($env:PORT) { $env:PORT } else { "8000" }

docker build -t $Image .
docker run -d --rm --name $Image -p "${Port}:8000" --env-file .env $Image

Write-Host "Kanban PM running at http://localhost:$Port"
