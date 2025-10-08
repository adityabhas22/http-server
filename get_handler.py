import os
from response_builder import get_date_header

ALLOWED_EXTENSIONS = {".html", ".txt", ".png", ".jpg", ".jpeg"}

def get_content_type(filename):
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".html":
        return "text/html; charset=utf-8"
    elif ext in [".txt", ".png", ".jpg", ".jpeg"]:
        return "application/octet-stream"
    else:
        return None

def handle_get(path, http_version):
    if not os.path.exists(path):
        return 404, {}, ""
    
    filename = os.path.basename(path)
    content_type = get_content_type(filename)
    
    if content_type is None:
        return 415, {}, ""
    
    with open(path, "rb") as f:
        file_content = f.read()
    
    headers = {
        "Content-Type": content_type,
        "Content-Length": str(len(file_content)),
        "Date": get_date_header(),
        "Server": "Multi-threaded HTTP Server"
    }
    
    if content_type == "application/octet-stream":
        headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    
    return 200, headers, file_content
