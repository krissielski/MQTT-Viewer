#!/usr/bin/env python3
"""
Database initialization and utilities for MQTT Temperature/Humidity Monitoring System.
"""

import sqlite3
import os
from datetime import datetime

DATABASE_PATH = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "mqtt_data.db"))

os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

def init_db():
    """Initialize the SQLite database with required tables and indexes."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts INTEGER NOT NULL,
            dev TEXT NOT NULL,
            msg_count INTEGER NOT NULL,
            temp REAL,
            humidity REAL,
            topic TEXT NOT NULL,
            received_ts INTEGER NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS device_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts INTEGER NOT NULL,
            dev TEXT NOT NULL,
            msg_count INTEGER NOT NULL,
            firmware_version TEXT,
            topic TEXT NOT NULL,
            received_ts INTEGER NOT NULL
        )
    ''')

    cursor.execute('CREATE INDEX IF NOT EXISTS idx_sensor_data_ts ON sensor_data(ts)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_sensor_data_dev ON sensor_data(dev)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_sensor_data_topic ON sensor_data(topic)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_device_info_ts ON device_info(ts)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_device_info_dev ON device_info(dev)')

    conn.commit()
    conn.close()

def insert_sensor_data(ts, dev, msg_count, temp, humidity, topic, received_ts):
    """Insert a sensor data record."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO sensor_data (ts, dev, msg_count, temp, humidity, topic, received_ts)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (ts, dev, msg_count, temp, humidity, topic, received_ts))
    conn.commit()
    conn.close()

def insert_device_info(ts, dev, msg_count, firmware_version, topic, received_ts):
    """Insert a device info record."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO device_info (ts, dev, msg_count, firmware_version, topic, received_ts)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (ts, dev, msg_count, firmware_version, topic, received_ts))
    conn.commit()
    conn.close()

def get_all_devices():
    """Get list of all unique device IDs."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT dev FROM sensor_data ORDER BY dev')
    devices = [row[0] for row in cursor.fetchall()]
    conn.close()
    return devices

def get_sensor_data_devices():
    """Get devices from sensor_data table."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT dev FROM sensor_data ORDER BY dev')
    devices = [row[0] for row in cursor.fetchall()]
    conn.close()
    return devices

def get_info_devices():
    """Get devices from device_info table."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT dev FROM device_info ORDER BY dev')
    devices = [row[0] for row in cursor.fetchall()]
    conn.close()
    return devices

def get_data_since(hours):
    """Get sensor data from the last N hours."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT ts, dev, msg_count, temp, humidity, topic, received_ts
        FROM sensor_data
        WHERE ts >= ?
        ORDER BY ts ASC
    ''', ((datetime.now().timestamp() - hours * 3600),))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_data_for_device_since(dev, hours):
    """Get sensor data for a specific device from the last N hours."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT ts, dev, msg_count, temp, humidity, topic, received_ts
        FROM sensor_data
        WHERE dev = ? AND ts >= ?
        ORDER BY ts ASC
    ''', (dev, datetime.now().timestamp() - hours * 3600))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_info_since(hours):
    """Get device info from the last N hours."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT ts, dev, msg_count, firmware_version, topic, received_ts
        FROM device_info
        WHERE ts >= ?
        ORDER BY ts DESC
    ''', ((datetime.now().timestamp() - hours * 3600),))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_data_paginated(page=1, per_page=100, dev=None, hours=None):
    """Get paginated sensor data."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    offset = (page - 1) * per_page
    params = []
    where = "1=1"
    if dev:
        where += " AND dev = ?"
        params.append(dev)
    if hours:
        where += " AND ts >= ?"
        params.append(datetime.now().timestamp() - hours * 3600)
    cursor.execute(f'''
        SELECT ts, dev, msg_count, temp, humidity, topic, received_ts
        FROM sensor_data
        WHERE {where}
        ORDER BY ts DESC
        LIMIT ? OFFSET ?
    ''', (*params, per_page, offset))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_info_paginated(page=1, per_page=100, dev=None, hours=None):
    """Get paginated device info."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    offset = (page - 1) * per_page
    params = []
    where = "1=1"
    if dev:
        where += " AND dev = ?"
        params.append(dev)
    if hours:
        where += " AND ts >= ?"
        params.append(datetime.now().timestamp() - hours * 3600)
    cursor.execute(f'''
        SELECT ts, dev, msg_count, firmware_version, topic, received_ts
        FROM device_info
        WHERE {where}
        ORDER BY ts DESC
        LIMIT ? OFFSET ?
    ''', (*params, per_page, offset))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_total_data_count(dev=None, hours=None):
    """Get total count of sensor data records."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    params = []
    where = "1=1"
    if dev:
        where += " AND dev = ?"
        params.append(dev)
    if hours:
        where += " AND ts >= ?"
        params.append(datetime.now().timestamp() - hours * 3600)
    cursor.execute(f'SELECT COUNT(*) FROM sensor_data WHERE {where}', tuple(params))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_total_info_count(dev=None, hours=None):
    """Get total count of device info records."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    params = []
    where = "1=1"
    if dev:
        where += " AND dev = ?"
        params.append(dev)
    if hours:
        where += " AND ts >= ?"
        params.append(datetime.now().timestamp() - hours * 3600)
    cursor.execute(f'SELECT COUNT(*) FROM device_info WHERE {where}', tuple(params))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_last_message():
    """Get the most recently received message."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT ts, dev, topic FROM sensor_data
        UNION ALL
        SELECT ts, dev, topic FROM device_info
        ORDER BY ts DESC LIMIT 1
    ''')
    row = cursor.fetchone()
    conn.close()
    return row

def get_messages_per_device():
    """Get message count per device."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT dev, COUNT(*) as count
        FROM sensor_data
        GROUP BY dev
        ORDER BY count DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_db_size():
    """Get database size in bytes."""
    if os.path.exists(DATABASE_PATH):
        return os.path.getsize(DATABASE_PATH)
    return 0

def cull_old_data(days=None, months=None):
    """Delete records older than specified time period."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    if days:
        cutoff_ts = datetime.now().timestamp() - days * 86400
        cursor.execute('DELETE FROM sensor_data WHERE ts < ?', (cutoff_ts,))
        cursor.execute('DELETE FROM device_info WHERE ts < ?', (cutoff_ts,))
    elif months:
        cutoff_ts = datetime.now().timestamp() - months * 30 * 86400
        cursor.execute('DELETE FROM sensor_data WHERE ts < ?', (cutoff_ts,))
        cursor.execute('DELETE FROM device_info WHERE ts < ?', (cutoff_ts,))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DATABASE_PATH}")