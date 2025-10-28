import json
import os
from datetime import datetime

DB_FILE = "clients.json"

def init_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f)

def save_client(user_id, username, message, service_type="консультация"):
    init_db()
    
    with open(DB_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    order_id = len(data) + 1
    data[order_id] = {
        "user_id": user_id,
        "username": username,
        "message": message,
        "service_type": service_type,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "new"
    }
    
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    
    return order_id

def get_client(order_id):
    init_db()
    with open(DB_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get(str(order_id))

def get_pending_requests():
    init_db()
    with open(DB_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    pending = {}
    for order_id, order_data in data.items():
        if order_data.get('status') == 'new':
            pending[order_id] = order_data
    return pending