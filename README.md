# Multi-threaded HTTP Server

A Python-based HTTP server built from scratch using socket programming, supporting concurrent connections, binary file transfers, and JSON uploads.

## Features

- **Multi-threaded Architecture**: Configurable thread pool (default: 10 threads)
- **HTTP Methods**: GET and POST support
- **Binary File Transfer**: Images (PNG, JPEG) and text files served as downloads
- **JSON Upload**: POST endpoint for uploading JSON data
- **Keep-Alive Connections**: Persistent connections with 30s timeout
- **Security**: Path traversal protection and host header validation
- **Comprehensive Logging**: Timestamped logs with thread information, saved to timestamped files in `logs/` directory

## Requirements

- Python 3
- No external dependencies (uses only standard library)

## Installation

```bash
git clone <repository-url>
cd http-server-project
```

## Directory Structure

```
project/
├── server.py                 # Main server entry point
├── thread_pool.py           # Thread pool management
├── request_parser.py        # HTTP request parsing
├── request_handler.py       # Connection and request handling
├── get_handler.py           # GET request handler
├── post_handler.py          # POST request handler
├── response_builder.py      # HTTP response builder
├── security.py              # Security validation
├── logger.py                # Logging utility
├── logs/                    # Timestamped log files (created at runtime)
└── resources/
    ├── index.html
    ├── about.html
    ├── contact.html
    ├── sample.txt
    ├── sample2.txt
    ├── logo.png
    ├── photo.jpg
    ├── large_image.png
    └── uploads/
```

## Usage

### Basic Usage

```bash
python3 server.py
```

Server starts on `http://127.0.0.1:8080`

### Custom Configuration

```bash
python3 server.py [port] [host] [max_threads]
```

Examples:

```bash
python3 server.py 8000                    # Custom port
python3 server.py 8000 0.0.0.0            # Custom port and host
python3 server.py 8000 0.0.0.0 20         # Custom port, host, and thread pool size
```

## API Endpoints

### GET Requests

- **GET /** - Serves `index.html`
- **GET /filename.html** - Serves HTML files (rendered in browser)
- **GET /filename.txt** - Downloads text files as binary
- **GET /filename.png** - Downloads PNG images as binary
- **GET /filename.jpg** - Downloads JPEG images as binary

### POST Requests

- **POST /upload** - Upload JSON data
  - Content-Type: `application/json`
  - Creates file in `resources/uploads/`
  - Returns JSON response with filepath

## Testing

### Test GET Requests

```bash
# View HTML in browser
curl http://localhost:8080/
curl http://localhost:8080/about.html

# Download files
curl -O http://localhost:8080/sample.txt
curl -O http://localhost:8080/logo.png
```

### Test POST Requests

```bash
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{"name": "test", "value": 123}'
```

### Test Security

```bash
# Should return 403 Forbidden
curl http://localhost:8080/../etc/passwd
curl -H "Host: evil.com" http://localhost:8080/

# Should return 400 Bad Request
curl -H "Host:" http://localhost:8080/
```

### Test Methods

```bash
# Should return 405 Method Not Allowed
curl -X PUT http://localhost:8080/index.html
curl -X DELETE http://localhost:8080/index.html
```

## Implementation Details

### Thread Pool Architecture

- Fixed pool of worker threads initialized at startup
- Connection queue for pending requests when pool is saturated
- Thread-safe queue with mutex synchronization
- Each thread processes connections from queue in a loop

### Binary File Transfer

- Files read in binary mode (`rb`)
- Sent as raw bytes through socket
- `Content-Type: application/octet-stream` for downloads
- `Content-Disposition: attachment` triggers browser download
- No encoding/decoding preserves data integrity

### Keep-Alive Implementation

- HTTP/1.1 defaults to keep-alive
- HTTP/1.0 defaults to close
- 30-second timeout between requests
- Maximum 100 requests per connection
- `Keep-Alive` header with timeout and max parameters

### Security Measures

1. **Path Traversal Protection**

   - Normalizes and validates all file paths
   - Ensures paths stay within `resources` directory
   - Blocks `..`, absolute paths, and double slashes

2. **Host Header Validation**
   - Checks host header matches server address
   - Accepts `localhost`, `127.0.0.1`, and actual host
   - Returns 400 for missing header, 403 for mismatch

### Error Handling

- Minimal try-except blocks (only for socket timeouts)
- Validation before processing
- Appropriate HTTP error codes returned
- All errors logged with timestamps

## Known Limitations

- Maximum request size: 8192 bytes
- No support for chunked transfer encoding
- No HTTPS/TLS support
- No compression support (gzip, deflate)
- Limited to GET and POST methods

## HTTP Status Codes

- **200 OK** - Successful GET request
- **201 Created** - Successful POST upload
- **400 Bad Request** - Malformed request or missing Host header
- **403 Forbidden** - Path traversal attempt or Host mismatch
- **404 Not Found** - File not found
- **405 Method Not Allowed** - Unsupported HTTP method
- **415 Unsupported Media Type** - Invalid file type or Content-Type
- **500 Internal Server Error** - Server error
- **503 Service Unavailable** - Thread pool exhausted

## License

MIT
