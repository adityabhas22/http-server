import os
import json
from datetime import datetime
import random
import string
from response_builder import get_date_header

UPLOADS_DIR = "resources/uploads"

def generate_filename():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_id = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
    return f"upload_{timestamp}_{random_id}.json"

def save_json_file(json_data):
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    filename = generate_filename()
    filepath = os.path.join(UPLOADS_DIR, filename)
    
    with open(filepath, "w") as f:
        json.dump(json_data, f, indent=2)
    
    return f"/uploads/{filename}"

def handle_post(headers, body):
    content_type = headers.get("Content-Type", "")
    
    if content_type != "application/json":
        return 415, {}, ""
    
    try:
        json_data = json.loads(body)
    except json.JSONDecodeError:
        return 400, {}, ""
    
    filepath = save_json_file(json_data)
    
    response_body = {
        "status": "success",
        "message": "File created successfully",
        "filepath": filepath
    }
    
    response_json = json.dumps(response_body)
    
    headers = {
        "Content-Type": "application/json",
        "Content-Length": str(len(response_json)),
        "Date": get_date_header(),
        "Server": "Multi-threaded HTTP Server"
    }
    
    return 201, headers, response_json
