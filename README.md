# Cross-Platform System Resource Monitor

A secure, modular, industry-standard monitoring solution designed to collect and centralize system resource metrics across bare-metal machines, virtual machines, and unprivileged Docker containers. 

This project uses a **Pull-based HTTP API Architecture**. Lightweight agents run locally on target hosts to expose safe, unprivileged REST endpoints, while a centralized monitoring script polls them on an hourly schedule.

---

## Features

* **Cross-Platform Compatibility:** Supports mixed environments containing Windows and Linux hosts.
* **Container-Safe Execution:** Designed to run cleanly inside Docker containers as an unprivileged application user (`UID 1000`).
* **Modular Design:** Resource metrics are isolated into discrete functions. New metrics can be added to the endpoint payload seamlessly.
* **Comprehensive Resource Tracking:**
  * CPU utilization percentage
  * RAM utilization (total, available, and percentage)
  * Disk usage (total, used, free, and percentage)
  * Disk I/O counters (read/write bytes and operation counts)
  * System hardware temperatures (where OS and permissions allow)

---

## Directory Structure

Set up your project repository or TrueNAS SCALE storage directory using the following layout:

```text
system-resource-monitor/
├── .venv/                  # Local PyCharm virtual environment (ignored by Git)
├── agent_collector.py      # Script deployed to target machines to expose metrics
├── monitor_central.py      # Script deployed centrally to poll target machines
└── requirements.txt        # Central monitor dependencies