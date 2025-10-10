import os

RESOURCES_DIR = "resources"

def validate_path(request_path):
    if request_path == "/":
        request_path = "/index.html"
    
    # More comprehensive path validation
    if ".." in request_path or request_path.startswith("//") or request_path.startswith("."):
        return None
    
    # Check for other dangerous patterns
    if any(char in request_path for char in ['\\', '\0', '\r', '\n']):
        return None
    
    clean_path = request_path.lstrip("/")
    full_path = os.path.join(RESOURCES_DIR, clean_path)
    
    abs_resources = os.path.abspath(RESOURCES_DIR)
    abs_requested = os.path.abspath(full_path)
    
    # Ensure the requested path is within the resources directory
    if not abs_requested.startswith(abs_resources + os.sep) and abs_requested != abs_resources:
        return None
    
    return abs_requested

def validate_host(host_header, server_host, server_port):
    if not host_header:
        return "missing"
    
    expected_hosts = [
        f"{server_host}:{server_port}",
        f"localhost:{server_port}",
        f"127.0.0.1:{server_port}"
    ]
    
    if server_port == 80:
        expected_hosts.extend([server_host, "localhost", "127.0.0.1"])
    
    if host_header in expected_hosts:
        return "valid"
    
    return "mismatch"
