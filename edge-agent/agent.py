import time
import json
import random
import sqlite3
import os
import requests
from datetime import datetime, timezone

# ----------------- CONFIGURATION ----------------- #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'offline_queue.db')

# Fetches the URL from Docker, but defaults to localhost if running locally
CLOUD_API_URL = os.getenv("CLOUD_API_URL", "http://localhost:8000/sync")

# Backoff configuration
consecutive_failures = 0
MAX_BACKOFF_SECONDS = 60 

# ----------------- DATABASE LOGIC ----------------- #
def init_db():
    conn = sqlite3.connect(DB_PATH) 
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS telemetry_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            payload JSON NOT NULL,
            synced BOOLEAN NOT NULL DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def save_to_queue(payload):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO telemetry_queue (payload) VALUES (?)', 
        (json.dumps(payload),)
    )
    conn.commit()
    conn.close()
    print("[DB] Network down. Data saved to offline queue.")

def get_unsynced_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, payload FROM telemetry_queue WHERE synced = 0')
    rows = cursor.fetchall()
    conn.close()
    return rows

def mark_as_synced(row_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE telemetry_queue SET synced = 1 WHERE id = ?', (row_id,))
    conn.commit()
    conn.close()

# ----------------- NETWORK LOGIC ----------------- #
def sync_offline_data():
    unsynced_rows = get_unsynced_data()
    if not unsynced_rows:
        return 

    print(f"[SYNC] Connection restored. Attempting burst upload of {len(unsynced_rows)} queued records...")
    
    for row in unsynced_rows:
        row_id = row[0]
        payload = json.loads(row[1]) 
        
        try:
            response = requests.post(CLOUD_API_URL, json=payload, timeout=3)
            if response.status_code in [200, 201]:
                mark_as_synced(row_id)
                print(f"  -> Synced record ID {row_id}")
        except requests.exceptions.RequestException:
            print("  -> Sync interrupted. Network lost again.")
            break 

def send_data(payload):
    global consecutive_failures
    
    try:
        response = requests.post(CLOUD_API_URL, json=payload, timeout=3)
        
        if response.status_code in [200, 201]:
            print("[NETWORK] Success! Data sent to cloud.")
            
            if consecutive_failures > 0:
                consecutive_failures = 0
                sync_offline_data()
        else:
            print(f"[NETWORK] Server error: {response.status_code}")
            save_to_queue(payload)
            
    except requests.exceptions.RequestException as e:
        print(f"[NETWORK] Connection failed.")
        save_to_queue(payload)
        consecutive_failures += 1 

# ----------------- SENSOR LOGIC ----------------- #
def generate_telemetry():
    return {
        "device_id": "edge_device_001", 
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature_celsius": round(random.uniform(36.5, 39.0), 2),
        "status": "active"
    }

def main():
    print("Starting Edge Agent with Backoff Logic... (Press Ctrl+C to stop)")
    init_db() 
    
    while True:
        payload = generate_telemetry()
        send_data(payload) 
        
        if consecutive_failures == 0:
            wait_time = 5 
        else:
            calculated_backoff = 2 ** consecutive_failures
            wait_time = min(calculated_backoff, MAX_BACKOFF_SECONDS)
            print(f"[BACKOFF] Network down. Waiting {wait_time} seconds before retrying...")
            
        time.sleep(wait_time)

if __name__ == "__main__":
    main()