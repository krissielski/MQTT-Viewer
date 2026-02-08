import os

MQTT_URL = os.environ.get("MQTT_URL", "broker.example.com")
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
USERNAME = os.environ.get("USERNAME", "")
PASSWORD = os.environ.get("PASSWORD", "")

DATA_TOPIC = os.environ.get("DATA_TOPIC", "iot/+/+/temp/+/data")
INFO_TOPIC = os.environ.get("INFO_TOPIC", "iot/+/+/temp/+/info")

LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

DATABASE_PATH = os.environ.get("DATABASE_PATH", "/data/mqtt_data.db")

MQTT_KEEPALIVE = int(os.environ.get("MQTT_KEEPALIVE", "60"))