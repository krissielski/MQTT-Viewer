# MQTT Temperature/Humidity Monitoring System

A complete MQTT-based temperature and humidity monitoring system that runs in Docker.

## Features

- **MQTT Subscriber**: Receives temperature/humidity data from multiple sensors
- **SQLite Database**: Stores all sensor data and device info messages
- **Web Interface**: 
  - Dashboard with interactive charts (dual Y-axis for temp/humidity)
  - Raw data viewer with filtering and pagination
  - Status page with system statistics
- **Docker Support**: Single container with supervisor for both services

## Quick Start

### 1. Configure MQTT Connection

Edit `config.py` with your MQTT broker details:

```python
MQTT_URL = "your-broker.example.com"
MQTT_PORT = 1883
USERNAME = "your-username"
PASSWORD = "your-password"
```

### 2. Build and Run with Docker Compose

```bash
docker-compose up -d --build
```

### 3. Access Web Interface

Open http://localhost:5000 in your browser.

## Project Structure

```
mqttViewer/
├── config.py              # MQTT configuration
├── mqtt_subscriber.py     # MQTT subscriber service
├── db.py                  # Database utilities
├── cull_data.py           # Data culling utility
├── app.py                 # Flask web application
├── templates/
│   ├── base.html          # Base template
│   ├── dashboard.html     # Chart dashboard
│   ├── data.html          # Raw data viewer
│   └── status.html        # Status page
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── supervisord.conf       # Process manager config
```

## Standalone Operation

To run outside Docker:

```bash
# Install dependencies
pip install -r requirements.txt

# Start MQTT subscriber (in one terminal)
python mqtt_subscriber.py

# Start Flask web server (in another terminal)
python app.py
```

## Configuration

All configuration is in `config.py`:

| Setting | Description |
|---------|-------------|
| MQTT_URL | MQTT broker hostname |
| MQTT_PORT | MQTT broker port (default: 1883) |
| USERNAME | MQTT username (optional) |
| PASSWORD | MQTT password (optional) |
| DATA_TOPIC | Topic pattern for sensor data |
| INFO_TOPIC | Topic pattern for device info |
| LOG_LEVEL | INFO, VERBOSE, or DEBUG |
| DATABASE_PATH | Path to SQLite database |

## Managing Data

Delete old data using the culling utility:

```bash
# Preview deletions (dry run)
python cull_data.py --days 30 --dry-run

# Actually delete data older than 30 days
python cull_data.py --days 30

# Delete data older than 6 months
python cull_data.py --months 6
```

## Health Check

The `/health` endpoint returns `{"status": "healthy"}` if the system is running correctly.

```bash
curl http://localhost:5000/health
```