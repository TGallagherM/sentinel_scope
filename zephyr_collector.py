import os
import platform
from fastapi import FastAPI
import psutil

app = FastAPI(title="System Metrics Monitor Agent")


# ==========================================
# MODULAR METRIC COLLECTION FUNCTIONS
# ==========================================

def get_cpu_metrics() -> dict:
    return {
        "usage_percentage": psutil.cpu_percent(interval=1.0)
    }


def get_ram_metrics() -> dict:
    mem = psutil.virtual_memory()
    return {
        "available_bytes": mem.available,
        "total_bytes": mem.total,
        "usage_percentage": mem.percent
    }


def get_disk_usage() -> dict:
    # Captures root/system drive usage
    path = "/" if platform.system() != "Windows" else "C:\\"
    try:
        usage = psutil.disk_usage(path)
        return {
            "total_bytes": usage.total,
            "used_bytes": usage.used,
            "free_bytes": usage.free,
            "usage_percentage": usage.percent
        }
    except Exception as e:
        return {"error": f"Could not read disk usage: {str(e)}"}


def get_disk_io() -> dict:
    try:
        io = psutil.disk_io_counters()
        if io is None:
            return {"error": "Disk I/O counters unavailable (common in specific container layers)"}
        return {
            "read_bytes": io.read_bytes,
            "write_bytes": io.write_bytes,
            "read_count": io.read_count,
            "write_count": io.write_count
        }
    except Exception as e:
        return {"error": f"Could not read Disk I/O: {str(e)}"}


def get_temperature_metrics() -> dict:
    """
    Collects temperatures dynamically based on OS availability.
    NOTE: Containers running as user 1000 cannot see host temperatures
    unless given host IPC/device namespace permissions.
    """
    system_os = platform.system()
    temps = {}

    if system_os == "Linux":
        if hasattr(psutil, "sensors_temperatures"):
            raw_temps = psutil.sensors_temperatures()
            if raw_temps:
                for name, entries in raw_temps.items():
                    for index, entry in enumerate(entries):
                        label = entry.label if entry.label else f"{name}_{index}"
                        temps[label] = entry.current
            else:
                temps["info"] = "No hardware temperature sensors detected or running in unprivileged container."
    elif system_os == "Windows":
        # psutil does not support Windows temperatures natively.
        # Industry standard falls back to WMI queries.
        try:
            import wmi
            w = wmi.WMI(namespace="root\\wmi")
            # This specific class requires Administrative or explicit WMI privileges on Windows
            temperature_monitors = w.MSAcpi_ThermalZoneTemperature()
            for index, monitor in enumerate(temperature_monitors):
                # CurrentTemperature is in tenths of a Kelvin
                celsius = (monitor.CurrentTemperature / 10.0) - 273.15
                temps[f"thermal_zone_{index}"] = round(celsius, 2)
        except Exception:
            temps["info"] = "WMI temperature access unavailable (requires admin privileges or wmi library)."

    return temps


# ==========================================
# API ROUTING
# ==========================================

@app.get("/metrics")
def collect_all_metrics():
    """
    Main orchestration endpoint. To add a metric, create a function
    above and add its key-value pairing here.
    """
    return {
        "hostname": platform.node(),
        "os": platform.system(),
        "os_release": platform.release(),
        "cpu": get_cpu_metrics(),
        "ram": get_ram_metrics(),
        "disk_usage": get_disk_usage(),
        "disk_io": get_disk_io(),
        "temperatures": get_temperature_metrics()
    }


if __name__ == "__main__":
    import uvicorn

    # Set to your desired internal agent port
    uvicorn.run(app, host="0.0.0.0", port=8000)