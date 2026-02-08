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

### Docker Compose (Recommended)

1. Clone or download the project files
2. Edit `config.py` with your MQTT broker settings
3. Run:
   ```bash
   docker-compose up -d --build
   ```

### Standalone (No Docker)

1. Install Python 3.11+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Edit `config.py` with your MQTT broker settings

---

## Configuration

All configuration is in `config.py`. Edit this file to customize the system.

### MQTT Settings

```python
MQTT_URL = "broker.example.com"      # Your MQTT broker hostname
MQTT_PORT = 1883                      # Broker port (default: 1883)
USERNAME = "user"                     # Broker username (optional)
PASSWORD = "pass"                     # Broker password (optional)
```

### Topic Configuration

```python
DATA_TOPIC = "iot/+/+/temp/+/data"    # Topics for temperature/humidity data
INFO_TOPIC = "iot/+/+/temp/+/info"    # Topics for device info/reset events
```

You can use MQTT wildcards:
- `+` matches any single topic level
- `#` matches any remaining levels

### Logging

```python
LOG_LEVEL = "INFO"  # Options: INFO, VERBOSE, DEBUG
```

- **INFO**: Basic operational messages (connections, subscriptions, info topics)
- **VERBOSE**: Detailed operational information
- **DEBUG**: All messages including raw payload data

### Database

```python
DATABASE_PATH = "/data/mqtt_data.db"  # Path inside Docker container
```

---

## Running the System

### Docker

```bash
# Build and start
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Stop and remove data volume
docker-compose down -v
```

### Standalone

Open two terminal windows:

**Terminal 1 - MQTT Subscriber:**
```bash
python mqtt_subscriber.py
```

**Terminal 2 - Web Server:**
```bash
python app.py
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
- **Sensors**: Checkboxes to select which sensors to display
- **Metrics**: Toggle temperature and/or humidity display
- **Time Range**: Select from Day, Week, Month, Year
- **Refresh**: Load new data with current settings

**Features:**
- Dual Y-axis: Temperature on left, Humidity on right
- Auto-scaling axes
- Color-coded lines per sensor
- Hover tooltips with detailed values

### Raw Data (`/data`)

View all stored data in tabular format.

**Filters:**
- **Sensor**: Filter by specific device ID
- **Time Range**: Show data from last 24 hours, 7 days, 30 days, or 365 days

**Data Tables:**
- **Sensor Data**: Shows timestamp, device, message count, temperature, humidity, topic, received time
- **Device Info**: Shows timestamp, device, message count, firmware version, topic, received time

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

**Dry Run (preview):**
```bash
# Preview what would be deleted
python cull_data.py --days 30 --dry-run
python cull_data.py --months 6 --dry-run
```

**Actually Delete:**
```bash
# Delete data older than 30 days
python cull_data.py --days 30

# Delete data older than 6 months
python cull_data.py --months 6
```

### Data Volume Estimates

With 5 sensors transmitting every 5 minutes:
- ~525,600 records per year
- Database size: ~50-100 MB per year

---

## Database Manual

### Location

**Docker:** `/data/mqtt_data.db` (in named volume)
**Standalone:** `./mqtt_data.db`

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
    topic TEXT,           -- Full MQTT topic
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
    topic TEXT,           -- Full MQTT topic
    received_ts INTEGER   -- When system received message
);
```

### Manual Queries

Open the database:
```bash
sqlite3 /data/mqtt_data.db
```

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

### MQTT Subscriber Not Connecting

1. Verify `config.py` has correct MQTT_URL and MQTT_PORT
2. Check broker is accessible from Docker host
3. View subscriber logs:
   ```bash
   docker-compose logs mqtt-monitor
   ```

### No Data Appearing

1. Check MQTT topic subscriptions match your device topics
2. Verify devices are publishing to the correct topics
3. Check `/status` page for last message timestamp
4. Enable DEBUG logging to see raw messages

### Web Interface Not Loading

1. Verify port 5000 is not in use:
   ```bash
   docker-compose ps
   ```
2. Check Flask logs:
   ```bash
   docker-compose logs
   ```

### Database Issues

1. Check database file exists:
   ```bash
   ls -la /data/mqtt_data.db
   ```
2. Verify permissions:
   ```bash
   chmod 666 /data/mqtt_data.db
   ```
3. Manually inspect:
   ```bash
   sqlite3 /data/mqtt_data.db ".tables"
   ```

### Reset Everything

To start fresh:
```bash
# Stop container and remove volume
docker-compose down -v

# Rebuild and start
docker-compose up -d --build
```

---

## Support

For issues or questions:
1. Check Docker logs for error messages
2. Verify configuration in `config.py`
3. Test MQTT connection independently
4. Check database manually with sqlite3