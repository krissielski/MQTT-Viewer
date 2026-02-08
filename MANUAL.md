# Complete User Manual

## Table of Contents

1. [System Overview](#system-overview)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the System](#running-the-system)
5. [Web Interface](#web-interface)
6. [Data Management](#data-management)
7. [Database Manual](#database-manual)
8. [Troubleshooting](#troubleshooting)

---

## System Overview

The MQTT Temperature/Humidity Monitoring System consists of three components:

1. **MQTT Subscriber** (`mqtt_subscriber.py`): Background service that connects to your MQTT broker and receives sensor data
2. **Flask Web Server** (`app.py`): Provides the web interface on port 5000
3. **SQLite Database**: Stores all sensor readings and device info messages

The system is designed to:
- Run completely in Docker using supervisor to manage both processes
- Persist data across container restarts via Docker volumes
- Provide a simple, easy-to-use web interface
- Support both Docker and standalone modes

### Expected MQTT Message Format

**Data Messages:**
```
Topic: iot/work/office/temp/A002/data
Payload: {"ts":1769964494,"dev":"A002","msg":17436,"temp":70.1,"RH":19.0}
```

**Info Messages (device resets/updates):**
```
Topic: iot/work/office/temp/A003/info
Payload: {"ts":1769964686,"dev":"A003","msg":0,"ver":"1.0.0"}
```

---

## Installation

### Prerequisites

- **Docker Mode**: Docker
- **Standalone Mode**: Python 3.11+

---

## Configuration

The system supports two configuration methods:

| Mode | Method |
|------|--------|
| Docker | Environment variables or `.env` file |
| Standalone | Edit `config.py` directly |

### Docker Mode Configuration

Create a `.env` file in the project directory:

```bash
# MQTT Broker Settings
MQTT_URL=your-broker.example.com
MQTT_PORT=1883
MQTT_USERNAME=your-username
MQTT_PASSWORD=your-password

# Topic Patterns (using MQTT wildcards)
DATA_TOPIC=iot/+/+/temp/+/data
INFO_TOPIC=iot/+/+/temp/+/info

# Logging Level: INFO, VERBOSE, DEBUG
LOG_LEVEL=INFO

# MQTT Keep-alive interval (seconds)
MQTT_KEEPALIVE=60
```

### Standalone Mode Configuration

Edit `config.py` directly with your broker settings:

```python
MQTT_URL = "your-broker.example.com"
MQTT_PORT = 1883
USERNAME = "your-username"
PASSWORD = "your-password"

DATA_TOPIC = "iot/+/+/temp/+/data"
INFO_TOPIC = "iot/+/+/temp/+/info"

LOG_LEVEL = "INFO"

DATABASE_PATH = "/home/kris/projects/mqttViewer/data/mqtt_data.db"

MQTT_KEEPALIVE = 60
```

### Configuration Reference

| Variable | Default | Description |
|----------|---------|-------------|
| MQTT_URL | broker.example.com | MQTT broker hostname |
| MQTT_PORT | 1883 | MQTT broker port |
| MQTT_USERNAME | (empty) | Broker username (optional) |
| MQTT_PASSWORD | (empty) | Broker password (optional) |
| DATA_TOPIC | iot/+/+/temp/+/data | Topic pattern for sensor data |
| INFO_TOPIC | iot/+/+/temp/+/info | Topic pattern for device info |
| LOG_LEVEL | INFO | Logging level (INFO, VERBOSE, DEBUG) |
| MQTT_KEEPALIVE | 60 | Keep-alive interval in seconds |

### Using MQTT Wildcards

- `+` matches any single topic level
- `#` matches any remaining levels

Example: `iot/work/office/temp/+/data` matches `iot/work/office/temp/A002/data` and `iot/work/office/temp/A003/data`

---

## Running the System

### Docker Mode (Recommended)

```bash
# Create volume for database persistence
docker volume create mqtt_data

# Build the image
docker build -t mqtt-viewer .

# Run the container
docker run -d \
  --name mqtt-viewer \
  -p 5000:5000 \
  -v mqtt_data:/data \
  --env-file .env \
  mqtt-viewer

# View logs to verify it's running
docker logs -f mqtt-viewer

# Stop the container
docker stop mqtt-viewer

# Stop and remove data volume (WARNING: deletes all data)
docker stop mqtt-viewer && docker rm mqtt-viewer && docker volume rm mqtt_data
```

### Standalone Mode

Open two terminal windows:

**Terminal 1 - MQTT Subscriber:**
```bash
cd /home/kris/projects/mqttViewer
python3 mqtt_subscriber.py
```

**Terminal 2 - Web Server:**
```bash
cd /home/kris/projects/mqttViewer
python3 app.py
```

### Health Check

Verify the system is running:
```bash
curl http://localhost:5000/health
```

Expected response: `{"status":"healthy"}`

---

## Web Interface

### Dashboard (`/`)

The main dashboard displays interactive charts of temperature and humidity data.

**Controls:**
- **Sensors**: Checkboxes to select which sensors to display (all selected by default)
- **Metrics**: Toggle temperature and/or humidity display
- **Time Range**: Select from Day, Week, Month, Year
- **Refresh**: Load new data with current settings

**Features:**
- Chart loads automatically on page visit with all sensors
- Dual Y-axis: Temperature on left, Humidity on right
- Auto-scaling axes
- Color-coded lines per sensor
- Hover tooltips with detailed values
- Humidity lines are dashed for easy distinction

### Raw Data (`/data`)

View all stored data in tabular format.

**Filters:**
- **Data Type**: Toggle between Sensor Data and Device Info
- **Sensor**: Filter by specific device ID
- **Time Range**: Select from 1 hour, 6 hours, 12 hours, 24 hours, 7 days
- Click "Apply" to load data with selected filters

**Data Tables:**
- **Sensor Data**: Shows timestamp, device, message count, temperature, humidity, received time
- **Device Info**: Shows timestamp, device, message count, firmware version, received time

**Pagination:** Navigate through large datasets (100 records per page)

### Status (`/status`)

System health and statistics dashboard.

**Displayed Information:**
- System uptime
- Total data samples stored
- Total info messages received
- Number of active sensors
- Database size
- Last message received (time and device)
- Messages per sensor breakdown

---

## Data Management

### Culling Old Data

Use the `cull_data.py` utility to delete old records.

**Docker Mode:**
```bash
docker exec mqtt-viewer python cull_data.py --days 30 --dry-run
docker exec mqtt-viewer python cull_data.py --days 30
```

**Standalone Mode:**
```bash
python3 cull_data.py --days 30 --dry-run
python3 cull_data.py --days 30
```

### Data Volume Estimates

With 5 sensors transmitting every 5 minutes:
- ~525,600 records per year
- Database size: ~25-40 MB per year

---

## Database Manual

### Location

| Mode | Location |
|------|----------|
| Docker | `/data/mqtt_data.db` (in named volume) |
| Standalone | `/home/kris/projects/mqttViewer/data/mqtt_data.db` |

### Accessing the Database

**Docker Mode:**
```bash
docker exec mqtt-viewer cat /data/mqtt_data.db > mqtt_data.db
docker exec mqtt-viewer sqlite3 /data/mqtt_data.db
```

**Standalone Mode:**
```bash
sqlite3 /home/kris/projects/mqttViewer/data/mqtt_data.db
```

### Schema

**sensor_data table:**
```sql
CREATE TABLE sensor_data (
    id INTEGER PRIMARY KEY,
    ts INTEGER,           -- Message timestamp (Unix)
    dev TEXT,             -- Device ID
    msg_count INTEGER,    -- Message count from device
    temp REAL,            -- Temperature (°F)
    humidity REAL,        -- Humidity (%)
    received_ts INTEGER   -- When system received message
);
```

**device_info table:**
```sql
CREATE TABLE device_info (
    id INTEGER PRIMARY KEY,
    ts INTEGER,           -- Message timestamp (Unix)
    dev TEXT,             -- Device ID
    msg_count INTEGER,    -- Message count from device
    firmware_version TEXT,-- Firmware version
    received_ts INTEGER   -- When system received message
);
```

### Manual Queries

**Useful queries:**

```sql
-- List all devices
SELECT DISTINCT dev FROM sensor_data;

-- Get recent data for a specific device
SELECT * FROM sensor_data WHERE dev = 'A002' ORDER BY ts DESC LIMIT 100;

-- Get data count per device
SELECT dev, COUNT(*) FROM sensor_data GROUP BY dev;

-- Get latest readings
SELECT * FROM sensor_data ORDER BY ts DESC LIMIT 10;

-- Check info messages
SELECT * FROM device_info ORDER BY ts DESC;

-- Show database size
SELECT page_count * page_size as bytes FROM pragma_page_count(), pragma_page_size();

-- Delete old data (example: older than 30 days)
DELETE FROM sensor_data WHERE ts < strftime('%s', 'now', '-30 days');
DELETE FROM device_info WHERE ts < strftime('%s', 'now', '-30 days');

-- Vacuum database to reclaim space after deletions
VACUUM;
```

---

## Troubleshooting

### Viewing Logs

**Docker Mode:**

Container logs (supervisor output):
```bash
docker logs -f mqtt-viewer
```

Detailed process logs (MQTT subscriber):
```bash
# Subscriber 
docker exec mqtt-viewer cat /var/log/supervisor/mqtt-subscriber.out.log
docker exec mqtt-viewer cat /var/log/supervisor/mqtt-subscriber.err.log

# Flask
docker exec mqtt-viewer cat /var/log/supervisor/flask.out.log
docker exec mqtt-viewer cat /var/log/supervisor/flask.err.log
```


**Standalone Mode:**

Logs appear in the terminal windows where you started the processes.

---

### MQTT Subscriber Not Connecting

1. Docker: Verify `.env` file has correct settings
2. Standalone: Verify `config.py` has correct settings
3. Check broker is accessible from Docker/host
4. View subscriber logs (see above)

### No Data Appearing

1. Check MQTT topic subscriptions match your device topics
2. Verify devices are publishing to the correct topics
3. Check `/status` page for last message timestamp
4. Enable DEBUG logging to see raw messages

### Web Interface Not Loading

1. Verify port 5000 is not in use
2. Check logs for errors

### Reset Everything

**Docker Mode:**
```bash
docker stop mqtt-viewer && docker rm mqtt-viewer && docker volume rm mqtt_data
docker build -t mqtt-viewer .
docker run -d --name mqtt-viewer -p 5000:5000 -v mqtt_data:/data --env-file .env mqtt-viewer
```

**Standalone Mode:**
```bash
rm -f /home/kris/projects/mqttViewer/data/mqtt_data.db
# Restart both terminals
```

---

## Support

For issues or questions:
1. Check logs for error messages
2. Verify configuration for your mode (Docker or standalone)
3. Test MQTT connection independently