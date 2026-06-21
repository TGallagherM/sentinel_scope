import os
import signal
import sys
import time
import json
import requests
import schedule

# List your target nodes running the agent script here
# Retrieve IP and Port separately from .env
target_ip = os.environ.get("TARGET_HOST_IP")
target_port = os.environ.get("TARGET_HOST_PORT")

target_url_1 = f"https://{target_ip}:{target_port}"

TARGET_COMPUTERS = [
    target_url_1,

    # "http://192.168.1.50:8000",  # Linux Bare Metal
    # "http://192.168.1.60:8000",  # Windows Bare Metal
    # "http://192.168.1.70:8000",  # Linux VM
    # "http://192.168.1.80:8000"  # Container Instance
]

def poll_metrics():
    print("--- Starting Hourly Metric Collection Process ---")

    for url in TARGET_COMPUTERS:
        endpoint = f"{url}/metrics"
        try:
            response = requests.get(endpoint, timeout=5)
            if response.status_code == 200:
                data = response.json()

                # For presentation/comparison purposes, isolating the output structure
                print(f"\n[SUCCESS] Connected to node: {data.get('hostname')} ({data.get('os')})")
                print(json.dumps(data, indent=4))

                # PLACEHOLDER: Insert database connection or file appending logic here

            else:
                print(f"[ERROR] Node {url} responded with status code: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"[CONNECTION FAILED] Unable to reach Agent at {url}: {str(e)}")

    print("\n--- Collection Process Complete. Waiting until next interval. ---\n")

def graceful_shutdown(signum, _frame):
    """Catches termination signals to exit the loop cleanly."""
    signal_name = "SIGTERM" if signum == signal.SIGTERM else "SIGINT"
    print(f"\n[INFO] Received {signal_name}. Shutting down Monitor cleanly...")
    sys.exit(0)  # Exits with a clean code 0

def main():
    # Register the signal handlers before starting the loop
    signal.signal(signal.SIGTERM, graceful_shutdown)  # Handles Docker stops/restarts
    signal.signal(signal.SIGINT, graceful_shutdown)  # Handles PyCharm stops (Ctrl+C)

    # Execute immediately on start
    poll_metrics()

    # Configure the 1-hour scheduling interval
    #schedule.every(1).hours.do(poll_metrics)
    schedule.every(1).minutes.do(poll_metrics)

    print("--- Sentinel Scope Monitor Active: Running background schedule ---")

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except SystemExit:
        print("\n[INFO] Monitor process stopped cleanly by user.")
        pass

if __name__ == "__main__":
    main()
