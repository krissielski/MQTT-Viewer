#!/usr/bin/env python3
"""
Flask Web Application for MQTT Temperature/Humidity Monitoring System.
"""

import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import config
except ImportError:
    print("ERROR: config.py not found. Please create config.py with MQTT settings.")
    sys.exit(1)

from flask import Flask, render_template, request, jsonify, redirect, url_for
import db

app = Flask(__name__)

start_time = time.time()

def format_timestamp(ts):
    """Convert Unix timestamp to human-readable format."""
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')

def get_uptime():
    """Get system uptime in seconds."""
    return int(time.time() - start_time)

def format_bytes(size):
    """Format bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

def format_uptime(seconds):
    """Format uptime in human-readable format."""
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    return " ".join(parts) if parts else "<1m"

@app.route('/')
def index():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    devices = db.get_all_devices()
    return render_template('dashboard.html', devices=devices)

@app.route('/data')
def data_viewer():
    devices = db.get_all_devices()
    page = request.args.get('page', 1, type=int)
    per_page = 100
    dev_filter = request.args.get('device', '')
    hours_filter = request.args.get('hours', '24')
    data_type = request.args.get('data_type', 'data')
    show_results = request.args.get('show_results', '0')

    hours = int(hours_filter)
    dev = dev_filter if dev_filter else None

    if data_type == 'data':
        records_raw = db.get_data_paginated(page, per_page, dev, hours)
        total = db.get_total_data_count(dev, hours)
        records = []
        for row in records_raw:
            records.append({
                'ts': format_timestamp(row[0]),
                'ts_raw': row[0],
                'dev': row[1],
                'msg_count': row[2],
                'temp': row[3],
                'humidity': row[4],
                'topic': row[5],
                'received_ts': format_timestamp(row[6])
            })
    else:
        records_raw = db.get_info_paginated(page, per_page, dev, hours)
        total = db.get_total_info_count(dev, hours)
        records = []
        for row in records_raw:
            records.append({
                'ts': format_timestamp(row[0]),
                'ts_raw': row[0],
                'dev': row[1],
                'msg_count': row[2],
                'firmware_version': row[3],
                'topic': row[4],
                'received_ts': format_timestamp(row[5])
            })

    return render_template('data.html',
                           devices=devices,
                           records=records,
                           data_type=data_type,
                           page=page,
                           per_page=per_page,
                           total_data=total,
                           current_device=dev_filter,
                           current_hours=hours,
                           show_results=show_results == '1')

@app.route('/status')
def status():
    uptime_seconds = get_uptime()
    total_data = db.get_total_data_count()
    total_info = db.get_total_info_count()
    devices = db.get_all_devices()
    last_msg = db.get_last_message()
    msg_per_device = db.get_messages_per_device()
    db_size = db.get_db_size()

    last_msg_time = format_timestamp(last_msg[0]) if last_msg else "No messages"
    last_msg_dev = last_msg[1] if last_msg else "N/A"

    return render_template('status.html',
                           uptime=format_uptime(uptime_seconds),
                           uptime_seconds=uptime_seconds,
                           total_data=total_data,
                           total_info=total_info,
                           devices=devices,
                           last_msg_time=last_msg_time,
                           last_msg_dev=last_msg_dev,
                           msg_per_device=msg_per_device,
                           db_size=format_bytes(db_size))

@app.route('/health')
def health():
    try:
        conn = sqlite3.connect(db.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM sensor_data')
        cursor.fetchone()
        conn.close()
        return jsonify({'status': 'healthy'}), 200
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

@app.route('/api/data')
def api_data():
    hours = int(request.args.get('hours', 24))
    devices = request.args.getlist('devices')

    if devices:
        all_data = []
        for dev in devices:
            all_data.extend(db.get_data_for_device_since(dev, hours))
    else:
        all_data = db.get_data_since(hours)

    data_dict = {}
    for row in all_data:
        ts, dev, msg_count, temp, humidity, topic, received_ts = row
        if dev not in data_dict:
            data_dict[dev] = {'timestamps': [], 'temps': [], 'humidity': []}
        data_dict[dev]['timestamps'].append(datetime.fromtimestamp(ts).isoformat())
        data_dict[dev]['temps'].append(temp)
        data_dict[dev]['humidity'].append(humidity)

    return jsonify(data_dict)

@app.route('/api/devices')
def api_devices():
    devices = db.get_all_devices()
    return jsonify(devices)

import sqlite3

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)