import threading
import queue
from request_handler import handle_connection
from logger import log

connection_queue = queue.Queue() #to hold connections.
active_threads = 0
threads_lock = threading.Lock()

def worker_thread(server_host, server_port):
    global active_threads
    
    while True:
        client_socket, client_addr = connection_queue.get()
        
        with threads_lock:
            active_threads += 1
        
        log(f"Connection dequeued, assigned to {threading.current_thread().name}")
        
        handle_connection(client_socket, client_addr, server_host, server_port) #hands connection to request handler
        
        with threads_lock:
            active_threads -= 1
        
        connection_queue.task_done() #removes connection from queue

def init_thread_pool(max_threads, server_host, server_port):
    for i in range(max_threads):
        thread = threading.Thread(target=worker_thread, args=(server_host, server_port), name=f"Thread-{i+1}", daemon=True) #create threads that wait pick connections from queue
        thread.start() 

def submit_connection(client_socket, client_addr):
    queue_size = connection_queue.qsize()
    if queue_size > 0:
        log(f"Warning: Thread pool saturated, queuing connection")
        log(f"Clients in queue: {queue_size}")
        print(f"Clients in queue: {queue_size}")
    connection_queue.put((client_socket, client_addr))

def get_active_threads():
    with threads_lock:
        return active_threads
