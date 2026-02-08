import os

# MQTT Configuration - EDIT THESE VALUES
MQTT_URL = "mqtt_broker_url.com"
MQTT_PORT = 1883
USERNAME = "client"
PASSWORD = "password"

# Topic subscription patterns (can use + and # wildcards)
DATA_TOPIC = "iot/+/+/temp/+/data"
INFO_TOPIC = "iot/+/+/temp/+/info"

# Logging level: INFO, VERBOSE, DEBUG
LOG_LEVEL = "INFO"

DATABASE_PATH = "/data/mqtt_data.db"

# Keep alive interval (seconds)
MQTT_KEEPALIVE = 60