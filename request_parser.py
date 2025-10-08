def parse_request(raw_data):
    if not raw_data:
        return None
    
    lines = raw_data.split("\r\n")
    if len(lines) < 1:
        return None
    
    request_line_parts = lines[0].split(" ")
    if len(request_line_parts) != 3:
        return None
    
    method, path, version = request_line_parts
    
    headers = {}
    body_start = 0
    for i in range(1, len(lines)):
        if lines[i] == "":
            body_start = i + 1
            break
        if ":" in lines[i]:
            key, value = lines[i].split(":", 1)
            headers[key.strip()] = value.strip()
    
    body = "\r\n".join(lines[body_start:]) if body_start > 0 else ""
    
    return {
        "method": method,
        "path": path,
        "version": version,
        "headers": headers,
        "body": body
    }
