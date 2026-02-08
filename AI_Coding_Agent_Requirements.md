# MQTT Temperature/Humidity Monitoring System - Requirements Document

## Project Overview

Build a complete MQTT-based temperature and humidity monitoring system that runs in Docker. The system will subscribe to MQTT messages from multiple sensors, store the data in a database, and provide a web interface for visualization and data inspection.

## System Architecture

The system consists of three main components running in a single Docker container:
1. **MQTT Subscriber** - Python service that receives and stores sensor data
2. **Database** - SQLite database for long-term data storage
3. **Web Interface** - Flask-based web application for data visualization and inspection

## Technical Stack

- **Language**: Python 3
- **MQTT Library**: paho-mqtt
- **Database**: SQLite
- **Web Framework**: Flask
- **Frontend**: HTML with basic JavaScript for graphing
- **Containerization**: Docker

## Detailed Requirements

### 1. MQTT Subscriber Component

#### 1.1 Connection & Subscription
- Connect to MQTT broker using configuration from `config.py` file
- Subscribe to both data and info topics using configurable topic patterns
- Default subscription topics:
  - `iot/+/+/temp/+/data` (for sensor data)
  - `iot/+/+/temp/+/info` (for device info/reset events)
- Topic subscription pattern must be user-configurable (editing Python file is acceptable)

#### 1.2 Config Configuration (`config.py`)
Create a separate `config.py` file containing:
```python
MQTT_URL = "broker.example.com"
MQTT_PORT = 1883
USERNAME = "user"
PASSWORD = "pass"
```
- Use environment variables OR volume-mounted file (whichever is easier to implement)

#### 1.3 Message Processing
- Parse incoming JSON payloads with the following fields:
  - `ts` - Unix timestamp
  - `dev` - Device ID
  - `msg` - Message count (incrementing number)
  - `temp` - Temperature in Fahrenheit (data topics only)
  - `RH` - Relative humidity percentage (data topics only)
  - `ver` - Firmware version (info topics only)

#### 1.4 Data Storage
- Store all received data messages in database with:
  - Timestamp (from message)
  - Device ID
  - Message count
  - Temperature
  - Humidity
  - Topic path (full MQTT topic)
  - Received timestamp (when message was received by system)
  
- Store all received info messages separately with:
  - Timestamp (from message)
  - Device ID
  - Message count
  - Firmware version
  - Topic path
  - Received timestamp

#### 1.5 Logging
- Implement user-settable logging levels: INFO, VERBOSE, DEBUG
- Logging level must be easily configurable (hard-coded constant at top of file is acceptable)
- Log all info topic messages (shows device reset events)
- Log connection events, subscription confirmations, errors

#### 1.6 Error Handling
- Best effort error handling
- Acceptable to exit with descriptive error message rather than recovering from all errors
- Log errors before exiting

#### 1.7 Configuration
- All user-editable configuration values at the top of the Python file
- Clearly marked with comments
- Acceptable configurations include:
  - MQTT topic subscription patterns
  - Logging level
  - Database path
  - Any other operational parameters

### 2. Database Component

#### 2.1 Database Choice
- Use SQLite (simple, file-based, zero configuration)

#### 2.2 Schema Requirements
- Create two tables:
  1. **sensor_data** - for data topic messages
  2. **device_info** - for info topic messages

- Include appropriate indexes for query performance
- Schema should support:
  - Querying by device ID
  - Querying by time range
  - Querying by topic

#### 2.3 Data Retention
- Default: retain all data forever
- Provide example Python utility script to cull old data based on time range
  - Example: delete records older than X days/months

#### 2.4 Expected Data Volume
- Maximum 5 sensors
- Each sensor transmits every 5 minutes
- Data volume calculation: 5 sensors × 12 messages/hour × 24 hours × 365 days = ~525,600 records/year

### 3. Web Interface Component

#### 3.1 Framework & Port
- Use Flask web framework
- Run on port 5000
- Simple HTML/JavaScript frontend (no complex frameworks required)

#### 3.2 Page 1: Graphical Dashboard

**Purpose**: Display temperature and humidity data graphically

**User Controls**:
- **Sensor Selection**: Checkboxes to select one or multiple sensors
- **Metric Selection**: Checkboxes for:
  - Temperature
  - Humidity
  - (Allow selecting both simultaneously)
- **Time Range**: Dropdown with options:
  - Day (last 24 hours)
  - Week (last 7 days)
  - Month (last 30 days)
  - Year (last 365 days)
- **Refresh Button**: Manually refresh graph with latest data

**Graph Requirements**:
- Display multiple sensors on the same graph
- Use different colored lines for each sensor
- Dual Y-axis support:
  - Left Y-axis: Temperature (°F)
  - Right Y-axis: Humidity (%)
- Auto-scaling for both axes
- X-axis: Time
- Include legend showing sensor ID and line color
- No real-time auto-refresh (manual refresh only)

**Implementation Notes**:
- Can use simple JavaScript charting library (Chart.js, Plotly, or similar)
- Keep implementation simple

#### 3.3 Page 2: Raw Data Viewer

**Purpose**: View raw data points and info messages with timestamps

**Filtering Controls**:
- **Sensor Selection**: Dropdown or checkboxes to select specific sensor(s)
- **Data Type Selection**:
  - Data messages (temp/humidity)
  - Info messages (firmware, resets)
  - Display in separate sections or tables
- **Time Range**: Filter by how far back to look

**Display Requirements**:
- Show data in table format
- Include all relevant fields:
  - For data: timestamp, device ID, message count, temp, humidity, received time
  - For info: timestamp, device ID, message count, firmware version, received time
- Display timestamps in human-readable format (not just Unix timestamp)
- Implement pagination if data volume is large (optional but recommended)

#### 3.4 Page 3: Status/Statistics Dashboard

**Purpose**: Show system health and interesting statistics

**Display Information**:
- System uptime
- Total number of data samples stored
- Total number of info messages
- Number of active sensors (unique device IDs)
- Last message received (time and sensor)
- Messages per sensor (breakdown)
- Database size
- Any other interesting statistics

**Note**: Skip this page if implementation becomes difficult or complicated

#### 3.5 Health Endpoint

**Endpoint**: `/health`

**Requirements**:
- Return HTTP 200 OK if system is running
- If easy to implement: verify database connectivity
- Can be used by Docker healthcheck
- Simple JSON response acceptable, e.g.: `{"status": "healthy"}`

### 4. Docker Requirements

#### 4.1 Container Structure
- Single container running all components:
  - MQTT subscriber (background service)
  - Flask web server
  - SQLite database (file on volume)

#### 4.2 Dockerfile Requirements
- Use appropriate Python base image
- Install all dependencies
- Copy application files
- Set up entry point to start both MQTT subscriber and Flask web server
- Expose port 5000

#### 4.3 Docker Compose
Provide `docker-compose.yml` with:
- Service definition
- Volume mounts for:
  - Database persistence
  - Configuration files (if needed)
- Port mapping (5000:5000)
- Environment variables or secrets configuration
- Health check using the `/health` endpoint

#### 4.4 Data Persistence
- SQLite database file should be stored on a Docker volume
- Ensure data persists across container restarts

### 5. Configuration Philosophy

**Principle**: Simplicity over flexibility
- Hard-coded values are acceptable (logging levels, paths, ports, etc.)
- All hard-coded values must be:
  - Clearly defined in code
  - Located at the top of files
  - Well-commented
  - Easy to modify

**User-Configurable Items**:
- MQTT broker connection details (via config.py)
- MQTT topic subscription patterns
- Logging levels
- Any critical operational parameters

### 6. Logging Requirements

#### 6.1 Logging Levels
Implement three levels:
- **INFO**: Basic operational messages (connections, subscriptions, info topic messages)
- **VERBOSE**: More detailed operational information
- **DEBUG**: Detailed debugging information (all messages, data values, etc.)

#### 6.2 Configuration
- User must be able to set logging level easily
- Hard-coded constant at top of file is acceptable
- Clear comments explaining each level

#### 6.3 What to Log
- MQTT connection events (connect, disconnect, reconnect)
- Subscription confirmations
- All info topic messages (device resets/firmware updates)
- Database operations (at DEBUG level)
- Errors and exceptions
- Web server requests (at VERBOSE or DEBUG level)

### 7. Deliverables

Provide the following outputs:

1. **Python Source Files**:
   - MQTT subscriber script
   - Flask web application
   - Database initialization script
   - Data culling utility script (example)
   - `config.py` template file

2. **Web Application Files**:
   - HTML templates
   - CSS files (if separate)
   - JavaScript files (if separate)

3. **Database Files**:
   - SQLite schema creation script
   - Database initialization code

4. **Docker Files**:
   - `Dockerfile`
   - `docker-compose.yml`
   - `.dockerignore` (if needed)

5. **Documentation**:
   - **Standalone Operation Guide**: Step-by-step instructions to run system outside Docker
   - **Docker Build Instructions**: How to build the Docker image
   - **Docker Run Instructions**: 
     - Command-line docker run command
     - docker-compose usage instructions
   - **Manual Setup Steps**: Any additional manual configuration required
   - **Complete User Manual**: Detailed explanation of how everything works
   - **Database Manual**: Instructions for:
     - Manually querying the database
     - Checking data
     - Editing data (if needed)
     - Culling old data using the utility script
     - Direct SQLite command examples

### 8. MQTT Topic Structure Reference

#### Topic Format:
```
root/site/area/sensor-type/deviceID/topic
```

#### Hierarchy:
1. **root**: `iot` (fixed)
2. **site**: Location (e.g., `home`, `work`)
3. **area**: Specific area (e.g., `office`, `kitchen`)
4. **sensor-type**: Type of sensor (e.g., `temp`)
5. **deviceID**: Unique device identifier (e.g., `A002`, `A003`)
6. **topic**: Message type (`data` or `info`)

#### Example Topics:
```
iot/work/office/temp/A002/data
iot/work/office/temp/A003/data
iot/work/office/temp/A003/info
```

#### Example Messages:

**Data message**:
```
Topic: iot/work/office/temp/A002/data
Payload: {"ts":1769964494,"dev":"A002","msg":17436,"temp":70.1,"RH":19.0}
```

**Info message**:
```
Topic: iot/work/office/temp/A003/info
Payload: {"ts":1769964686,"dev":"A003","msg":0,"ver":"1.0.0"}
```

### 9. Implementation Guidelines

#### 9.1 Simplicity First
- When in doubt, choose the easier/less complicated method
- Don't over-engineer solutions
- Simple tech stack (Flask, HTML, basic JavaScript)

#### 9.2 Error Handling Philosophy
- Best effort to handle errors and unexpected cases
- Exiting with a clear error description is acceptable
- No need to recover from all errors if it makes coding difficult
- Log errors clearly before exiting

#### 9.3 Code Organization
- Keep code modular and readable
- Use clear variable and function names
- Include comments for complex logic
- Group related configuration at the top of files

#### 9.4 Testing Considerations
- Code should be testable outside Docker environment
- Provide clear instructions for standalone testing
- Include example data or test scenarios in documentation

### 10. Success Criteria

The system is successful if it:
1. ✅ Connects to MQTT broker and receives messages
2. ✅ Stores all data and info messages in SQLite database
3. ✅ Web interface displays graphs with selectable sensors and time ranges
4. ✅ Raw data viewer allows inspection of stored data
5. ✅ System runs completely in Docker container
6. ✅ Data persists across container restarts
7. ✅ Health endpoint responds correctly
8. ✅ Logging is configurable and helpful for debugging
9. ✅ All documentation is clear and complete
10. ✅ System is easy to deploy and operate

---

## Notes to AI Coding Agent

- This is a personal project - prioritize simplicity and ease of use
- Hard-coded values are acceptable if clearly documented
- Focus on functionality over fancy features
- Provide complete, runnable code
- Include comprehensive documentation
- Test instructions should be clear enough for someone unfamiliar with the project
- When making design decisions, favor the simpler approach
