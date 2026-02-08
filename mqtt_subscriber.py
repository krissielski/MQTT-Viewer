#!/usr/bin/env python3
"""
MQTT Subscriber - Receives temperature/humidity data from sensors and stores in database.
Runs as a separate process from the Flask web server.
"""

import sys
import os
import signal
import json
import time
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import paho.mqtt.client as mqtt
import db

try:
    import config
except ImportError:
    print("ERROR: config.py not found. Please create config.py with MQTT settings.")
    sys.exit(1)

LOG_LEVEL = config.LOG_LEVEL.upper()
LOG_LEVEL_VALUE = {
    'INFO': logging.INFO,
    'VERBOSE': 15,
    'DEBUG': logging.DEBUG
}.get(LOG_LEVEL, logging.INFO)

logging.basicConfig(
    level=LOG_LEVEL_VALUE,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

DATA_TOPICS = [config.DATA_TOPIC]
INFO_TOPICS = [config.INFO_TOPIC]
ALL_TOPICS = DATA_TOPICS + INFO_TOPICS

MQTT_URL = config.MQTT_URL
MQTT_PORT = config.MQTT_PORT
USERNAME = config.USERNAME
PASSWORD = config.PASSWORD
MQTT_KEEPALIVE = config.MQTT_KEEPALIVE

running = True
client = None

def signal_handler(signum, frame):
    global running, client
    if not running:
        return
    running = False
    logger.info(f"Received signal {signum}, shutting down...")
    if client is not None:
        try:
            client.disconnect()
            client.loop_stop()
        except Exception:
            pass
    time.sleep(0.5)

MQTT_REASON_CODES = {
    0: "Connection successful",
    1: "Incorrect protocol version",
    2: "Invalid client identifier",
    3: "Server unavailable",
    4: "Bad username or password",
    5: "Not authorized",
    128: "Unspecified error",
}

def get_reason_description(code):
    return MQTT_REASON_CODES.get(code, f"Unknown error (code {code})")

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        logger.info(f"Connected to MQTT broker at {MQTT_URL}:{MQTT_PORT}")
        for topic in ALL_TOPICS:
            client.subscribe(topic)
            logger.info(f"Subscribed to {topic}")
    else:
        reason_desc = get_reason_description(reason_code)
        logger.error(f"Failed to connect to MQTT broker. Reason code: {reason_code} ({reason_desc})")
        if reason_code == 5:
            logger.error("Check username/password credentials")
        elif reason_code == 128:
            logger.error("Network error or TLS issue. Check broker URL and port.")
        sys.exit(1)

def on_disconnect(client, userdata, flags, reason_code, properties):
    reason_desc = get_reason_description(reason_code)
    logger.warning(f"Disconnected from MQTT broker. Reason code: {reason_code} ({reason_desc})")
    if running:
        logger.info("Attempting to reconnect in 5 seconds...")
        time.sleep(5)

def on_message(client, userdata, msg):
    received_ts = int(time.time())
    topic = msg.topic
    payload_str = msg.payload.decode('utf-8')

    if LOG_LEVEL_VALUE == logging.DEBUG:
        logger.debug(f"Received message on {topic}: {payload_str}")

    try:
        payload = json.loads(payload_str)
        ts = payload.get('ts')
        dev = payload.get('dev')
        msg_count = payload.get('msg')

        if not all([ts, dev, msg_count is not None]):
            logger.warning(f"Missing required fields in message: {payload_str}")
            return

        if 'info' in topic:
            firmware_version = payload.get('ver')
            db.insert_device_info(ts, dev, msg_count, firmware_version, received_ts)
            logger.info(f"Device info: {dev} firmware={firmware_version} msg={msg_count}")
        else:
            temp = payload.get('temp')
            humidity = payload.get('RH')
            db.insert_sensor_data(ts, dev, msg_count, temp, humidity, received_ts)
            if LOG_LEVEL == 'VERBOSE':
                logger.info(f"Data: {dev} temp={temp}F RH={humidity}% msg={msg_count}")
            elif LOG_LEVEL == 'DEBUG':
                logger.debug(f"Data: {dev} temp={temp}F RH={humidity}% msg={msg_count}")

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON message: {e} - Payload: {payload_str}")
    except Exception as e:
        logger.error(f"Error processing message: {e}")

def main():
    global client
    logger.info("Starting MQTT Subscriber...")
    logger.info(f"Log level: {config.LOG_LEVEL}")
    logger.info(f"Database: {config.DATABASE_PATH}")

    if not os.path.exists(os.path.dirname(config.DATABASE_PATH)):
        os.makedirs(os.path.dirname(config.DATABASE_PATH), exist_ok=True)

    db.init_db()
    logger.info("Database initialized")

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.tls_set()
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    if USERNAME and PASSWORD:
        client.username_pw_set(USERNAME, PASSWORD)

    logger.info(f"Connecting to MQTT broker at {MQTT_URL}:{MQTT_PORT}...")

    try:
        client.connect(MQTT_URL, MQTT_PORT, MQTT_KEEPALIVE)
        client.loop_start()

        while running:
            time.sleep(0.5)

    except Exception as e:
        logger.error(f"Failed to connect to MQTT broker: {e}")
        sys.exit(1)

    logger.info("MQTT Subscriber shut down complete.")

if __name__ == "__main__":
    main()