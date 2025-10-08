from request_parser import parse_request
from security import validate_path, validate_host
from get_handler import handle_get
from post_handler import handle_post
from response_builder import build_response, get_date_header
from logger import log

MAX_REQUESTS_PER_CONNECTION = 100
KEEP_ALIVE_TIMEOUT = 30

def send_error_response(client_socket, status_code, connection_header):
    headers = {
        "Date": get_date_header(),
        "Server": "Multi-threaded HTTP Server",
        "Connection": connection_header,
        "Content-Length": "0"
    }
    
    if status_code == 503:
        headers["Retry-After"] = "10"
    
    response = build_response(status_code, headers, "")
    client_socket.sendall(response)

def handle_connection(client_socket, client_addr, server_host, server_port):
    log(f"Connection from {client_addr[0]}:{client_addr[1]}")
    
    request_count = 0
    
    while request_count < MAX_REQUESTS_PER_CONNECTION:
        client_socket.settimeout(KEEP_ALIVE_TIMEOUT)
        
        try:
            raw_data = client_socket.recv(8192).decode("utf-8")
        except:
            break
        
        if not raw_data:
            break
        
        request = parse_request(raw_data)
        
        if not request:
            send_error_response(client_socket, 400, "close")
            break
        
        method = request["method"]
        path = request["path"]
        version = request["version"]
        headers = request["headers"]
        body = request["body"]
        
        log(f"Request: {method} {path} {version}")
        
        host_header = headers.get("Host")
        host_status = validate_host(host_header, server_host, server_port)
        
        if host_status == "missing":
            log("Host validation: missing header ✗")
            send_error_response(client_socket, 400, "close")
            break
        elif host_status == "mismatch":
            log(f"Host validation: {host_header} ✗")
            send_error_response(client_socket, 403, "close")
            break
        else:
            log(f"Host validation: {host_header} ✓")
        
        connection_header = headers.get("Connection", "").lower()
        if version == "HTTP/1.0":
            keep_alive = (connection_header == "keep-alive")
        else:
            keep_alive = (connection_header != "close")
        
        response_connection = "keep-alive" if keep_alive else "close"
        
        if method == "GET":
            safe_path = validate_path(path)
            if safe_path is None:
                log(f"Path validation failed: {path}")
                send_error_response(client_socket, 403, response_connection)
                if not keep_alive:
                    break
                request_count += 1
                continue
            
            status_code, response_headers, response_body = handle_get(safe_path, version)
            
            response_headers["Connection"] = response_connection
            if keep_alive:
                response_headers["Keep-Alive"] = "timeout=30, max=100"
            
            response = build_response(status_code, response_headers, response_body)
            client_socket.sendall(response)
            
            if status_code == 200:
                if isinstance(response_body, bytes):
                    log(f"Response: {status_code} OK ({len(response_body)} bytes transferred)")
                else:
                    log(f"Response: {status_code} OK")
            else:
                log(f"Response: {status_code}")
        
        elif method == "POST":
            status_code, response_headers, response_body = handle_post(headers, body)
            
            response_headers["Connection"] = response_connection
            if keep_alive:
                response_headers["Keep-Alive"] = "timeout=30, max=100"
            
            response = build_response(status_code, response_headers, response_body)
            client_socket.sendall(response)
            
            log(f"Response: {status_code}")
        
        else:
            send_error_response(client_socket, 405, response_connection)
            log(f"Response: 405 Method Not Allowed")
            if not keep_alive:
                break
            request_count += 1
            continue
        
        log(f"Connection: {response_connection}")
        
        if not keep_alive:
            break
        
        request_count += 1
    
    client_socket.close()
