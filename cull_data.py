#!/usr/bin/env python3
"""
Data culling utility - Delete old records from the database.
Run this script to remove data older than a specified time period.

Usage:
    python cull_data.py --days 30      # Delete data older than 30 days
    python cull_data.py --months 6     # Delete data older than 6 months
    python cull_data.py --dry-run --days 30  # Preview what would be deleted
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import DATABASE_PATH, cull_old_data, init_db

def cull_data_main():
    parser = argparse.ArgumentParser(description='Cull old data from MQTT database')
    parser.add_argument('--days', type=int, help='Delete data older than N days')
    parser.add_argument('--months', type=int, help='Delete data older than N months')
    parser.add_argument('--dry-run', action='store_true', help='Preview deletions without executing')
    args = parser.parse_args()

    if not args.days and not args.months:
        parser.error('Must specify --days or --months')

    if not os.path.exists(DATABASE_PATH):
        print(f"Database not found at {DATABASE_PATH}")
        sys.exit(1)

    init_db()

    from datetime import datetime
    import sqlite3

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    if args.days:
        cutoff_ts = datetime.now().timestamp() - args.days * 86400
        cursor.execute('SELECT COUNT(*) FROM sensor_data WHERE ts < ?', (cutoff_ts,))
        data_count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM device_info WHERE ts < ?', (cutoff_ts,))
        info_count = cursor.fetchone()[0]
        print(f"[DRY RUN] Would delete {data_count} data records and {info_count} info records older than {args.days} days")
    elif args.months:
        cutoff_ts = datetime.now().timestamp() - args.months * 30 * 86400
        cursor.execute('SELECT COUNT(*) FROM sensor_data WHERE ts < ?', (cutoff_ts,))
        data_count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM device_info WHERE ts < ?', (cutoff_ts,))
        info_count = cursor.fetchone()[0]
        print(f"[DRY RUN] Would delete {data_count} data records and {info_count} info records older than {args.months} months")

    conn.close()

    if args.dry_run:
        print("No changes made (dry run mode)")
    else:
        confirm = input("Proceed with deletion? (yes/no): ")
        if confirm.lower() == 'yes':
            cull_old_data(days=args.days, months=args.months)
            print("Data deletion complete.")
        else:
            print("Deletion cancelled.")

if __name__ == "__main__":
    cull_data_main()