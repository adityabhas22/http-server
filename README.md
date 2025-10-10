# Multi-threaded HTTP Server

A Python-based HTTP server built from scratch using socket programming, supporting concurrent connections, binary file transfers, and JSON uploads. This repository is a submission for my Computer Networks course final term project.

## Features

- **Multi-threaded Architecture**: Configurable thread pool (default: 10 threads)
- **HTTP Methods**: GET and POST support
- **Binary File Transfer**: Images (PNG, JPEG) and text files served as downloads
- **JSON Upload**: POST endpoint for uploading JSON data
- **Security**: Path traversal protection and host header validation
- **Logging**: Timestamped logs with thread information, saved to timestamped files in `logs/` directory to analyze server logs post shutdown

## Installation

```bash
git clone https://github.com/adityabhas22/http-server.git
cd http-server

```

## Usage

### Standard Config

```bash
python server.py
```

Server starts on `http://127.0.0.1:8080`

### Custom Config

```bash
python server.py [port] [host] [max_threads]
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
curl -O http://localhost:8080/laptop_2mb.png
```

### Test POST Requests

```bash
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{"className": "Computer Networks", "batch": 2028}'
```

## Implementation Details

### Thread Pool Architecture

- Fixed pool of worker threads initialized at startup
- These threads are actively waiting to pickup clients from the connection queue
- Connection queue for pending requests when threads are all active
- Queue is thread safe in default implementation of Queue library
- Each thread handes off the connection to a client handler

### Binary File Transfer

- Files read in binary mode (`rb`)
- Sent as raw bytes through socket
- `Content-Type: application/octet-stream` for downloads
- `Content-Disposition: attachment` triggers browser download
- No encoding/decoding preserves data integrity

### Architecture Details

The server spawns threads at startup, these threads pickup client connections from the queue.
These threads submit the connection to a client handler, the client handler parses the HTTP request, does the necessary checks and routes the request accordingly.

### Security Measures

1. **Path Traversal Protection**

   - Normalizes and validates all file paths
   - Ensures paths stay within `resources` directory
   - Blocks `..`, absolute paths, and double slashes

2. **Host Header Validation**
   - Checks host header matches server address
   - Accepts `localhost`, `127.0.0.1`, and actual host
   - Returns 400 for missing header, 403 for mismatch

## Known Limitations

- Maximum request size: 8192 bytes
- No support for chunked transfer encoding
- No HTTPS/TLS support
- No compression support (gzip, deflate)
- Limited to GET and POST methods
