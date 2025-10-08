from datetime import datetime

STATUS_CODES = {
    200: "OK",
    201: "Created",
    400: "Bad Request",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    415: "Unsupported Media Type",
    500: "Internal Server Error",
    503: "Service Unavailable"
}

def get_date_header():
    return datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S GMT")

def get_status_line(code):
    return f"HTTP/1.1 {code} {STATUS_CODES.get(code, 'Unknown')}"

def build_response(status_code, headers, body):
    response_lines = [get_status_line(status_code)]
    
    for key, value in headers.items():
        response_lines.append(f"{key}: {value}")
    
    response_lines.append("")
    response_lines.append("")
    
    header_bytes = "\r\n".join(response_lines).encode("utf-8")
    
    if isinstance(body, bytes):
        return header_bytes + body
    else:
        return header_bytes + body.encode("utf-8")
