import socket
import threading
from queue import Queue
import time
from datetime import datetime

def scan_port(target, port, results):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((target, port))
        if result == 0:
            results.append((port, "open"))
        else:
            results.append((port, "closed"))
        sock.close()
    except Exception as e:
        results.append((port, f"error: {str(e)}"))

def port_scan(target, start_port, end_port):
    results = []
    threads = []
    queue = Queue()

    # Add ports to queue
    for port in range(start_port, end_port + 1):
        queue.put(port)

    def worker():
        while not queue.empty():
            port = queue.get()
            scan_port(target, port, results)
            queue.task_done()

    # Create threads
    for _ in range(50):  # Adjust number of threads as needed
        thread = threading.Thread(target=worker)
        thread.daemon = True
        threads.append(thread)
        thread.start()

    # Wait for all threads to complete
    queue.join()

    return sorted(results, key=lambda x: x[0])

def generate_report(target, results):
    open_ports = [port for port, status in results if status == "open"]
    closed_ports = [port for port, status in results if status == "closed"]
    error_ports = [port for port, status in results if status.startswith("error")]

    report = f"""
Port Scan Report
================
Target: {target}
Scan Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
================

Summary:
- Total Ports Scanned: {len(results)}
- Open Ports: {len(open_ports)}
- Closed Ports: {len(closed_ports)}
- Errors: {len(error_ports)}

Open Ports:
{', '.join(map(str, open_ports)) if open_ports else 'None'}

Details:
{chr(10).join([f'Port {port}: {status}' for port, status in results])}
"""
    return report

def main():
    target = input("Enter target host (e.g., 127.0.0.1): ")
    start_port = int(input("Enter start port: "))
    end_port = int(input("Enter end port: "))
    
    print(f"\nScanning {target} ports {start_port}-{end_port}...")
    start_time = time.time()
    
    results = port_scan(target, start_port, end_port)
    report = generate_report(target, results)
    
    print(f"\nScan completed in {time.time() - start_time:.2f} seconds")
    print(report)
    
    # Save report to file
    with open(f"port_scan_{target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", "w") as f:
        f.write(report)

if __name__ == "__main__":
    main()