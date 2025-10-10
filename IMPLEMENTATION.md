# HTTP Server Implementation Overview

## Architecture Summary

This HTTP server follows a **modular, functional approach** with clear separation of concerns across 9 Python files.
This ensures that the code is easily readable.

## File Structure & Responsibilities

### Core Files

1. **server.py** (Entry Point)

   - Parse command-line arguments (port, host, thread pool size)
   - Create and bind TCP socket
   - Listen for connections (queue size: 50)
   - Accept connections in infinite loop
   - Submit connections to thread pool
   - Handle Ctrl+C gracefully

2. **thread_pool.py** (Concurrency Layer)

   - Initialize fixed pool of worker threads at startup
   - Maintain thread-safe connection queue (using queue.Queue)
   - Worker threads continuously pull from queue
   - Track active thread count with mutex
   - Log queue saturation warnings

3. **request_handler.py** (Connection Handler)
   - Main handler for each client connection
   - Implement keep-alive loop (max 100 requests, 30s timeout)
   - Receive raw HTTP data (up to 8192 bytes)
   - Coordinate request parsing, security checks, and routing
   - Send responses back to client
   - Close connection when appropriate

### Request Processing

4. **request_parser.py**

   - Parse raw HTTP request string
   - Extract: method, path, HTTP version, headers, body
   - Return structured dictionary or None if malformed
   - Split on CRLF, parse request line and headers

5. **security.py**

   - `validate_path()`: Prevent directory traversal attacks

     - Normalize paths, check for "..", absolute paths
     - Ensure final path stays within resources/ directory
     - Return sanitized absolute path or None

   - `validate_host()`: Check Host header
     - Match against server's host:port
     - Accept localhost, 127.0.0.1 variations
     - Return: "valid", "missing", or "mismatch"

### Request Handlers

6. **get_handler.py**

   - Serve files from resources/ directory
   - Map "/" to "index.html"
   - Determine Content-Type by extension:
     - .html → text/html (rendered)
     - .txt, .png, .jpg, .jpeg → application/octet-stream (download)
   - Read files in binary mode
   - Return 415 for unsupported file types
   - Return 404 if file doesn't exist

7. **post_handler.py**
   - Accept only application/json Content-Type
   - Parse and validate JSON body
   - Generate unique filename: upload_TIMESTAMP_RANDOM.json
   - Save to resources/uploads/
   - Return 201 with JSON response containing filepath
   - Return 400 for invalid JSON, 415 for wrong Content-Type

### Response Building

8. **response_builder.py**

   - Build complete HTTP response from parts
   - Format status line (HTTP/1.1 200 OK)
   - Add all headers with proper CRLF
   - Combine headers + body (handling both string and bytes)
   - Generate RFC 7231 formatted Date header
   - Map status codes to text

9. **logger.py**
   - Single logging function with timestamp
   - Include thread name for worker threads
   - Format: [YYYY-MM-DD HH:MM:SS] [Thread-N] message

## Data Flow

```
Client Request
    ↓
server.py: Accept connection
    ↓
thread_pool.py: Queue connection → Assign to worker thread
    ↓
request_handler.py: Receive raw data
    ↓
request_parser.py: Parse HTTP request
    ↓
security.py: Validate host header and path
    ↓
[GET] → get_handler.py: Serve file
[POST] → post_handler.py: Save JSON
    ↓
response_builder.py: Build HTTP response
    ↓
request_handler.py: Send response to client
    ↓
Keep-alive loop or close connection
```

## Testing Strategy

1. **Functional Tests**: All endpoints (GET HTML, GET binary, POST JSON)
2. **Security Tests**: Path traversal, host validation
3. **Error Tests**: 404, 405, 415, 400, 403
4. **Binary Integrity**: Checksum verification of downloaded files
5. **Concurrency Tests**: Multiple simultaneous connections
6. **Keep-Alive Tests**: Multiple requests on same connection

## Performance Characteristics

- **Concurrency**: Configurable (default 10 threads)
- **Max connections**: Limited by thread pool + queue
- **Request size**: 8192 bytes max
- **File size**: No limit (read entirely into memory)
- **Connection timeout**: 30 seconds idle
- **Requests per connection**: 100 max

## Code Style

- No classes or OOP for simplicity, since we don't need to reproduce this.
- Short, focused functions that adhere to DRY principle.
- Clear variable names
