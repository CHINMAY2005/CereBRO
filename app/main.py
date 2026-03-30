# app/main.py
import multiprocessing
import uvicorn
import time
import os
from app.ui.gui import launch

def find_free_port(start_port=8000, max_port=8100):
    import socket
    for port in range(start_port, max_port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except socket.error:
                continue
    return 8000

def run_api(port):
    uvicorn.run("app.backend.main:app", host="127.0.0.1", port=port, log_level="info")

if __name__ == "__main__":
    multiprocessing.freeze_support()
    
    # 1. Find dynamic port to prevent zombie conflicts
    api_port = find_free_port()
    os.environ["API_PORT"] = str(api_port)
    print(f"Starting API on port {api_port}...")
    
    # Start the backend API server in a separate process
    api_process = multiprocessing.Process(target=run_api, args=(api_port,), daemon=True)
    api_process.start()
    
    # Wait a moment for the server to spin up
    time.sleep(2)
    
    # Launch UI (blocks until closed)
    try:
        launch()
    finally:
        # Guarantee server is killed when UI exits
        api_process.terminate()
        api_process.join()
