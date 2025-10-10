import socket
import sys
import signal
from thread_pool import init_thread_pool, submit_connection, get_active_threads
from logger import log, init_logging

def signal_handler(sig, frame):
    log("Server shutting down...")
    sys.exit(0)

def main():
    host = "127.0.0.1"
    port = 8080
    max_threads = 10
    
    #Parsing in line args for host, port, max threads.
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    if len(sys.argv) > 2:
        host = sys.argv[2]
    if len(sys.argv) > 3:
        max_threads = int(sys.argv[3])
    
    # Initialize logging
    init_logging()
    
    signal.signal(signal.SIGINT, signal_handler) #Handles ctrl + c gracefully during shutdown
    
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) #allows reusal of address without errors when restarting server
    server_socket.bind((host, port))
    server_socket.listen(50)
    
    log(f"HTTP Server started on http://{host}:{port}")
    log(f"Thread pool size: {max_threads}")
    log(f"Serving files from 'resources' directory")
    log("Press Ctrl+C to stop the server")
    
    init_thread_pool(max_threads, host, port)
    
    while True:
        client_socket, client_addr = server_socket.accept()
        submit_connection(client_socket, client_addr)

if __name__ == "__main__":
    main()
