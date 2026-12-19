# sandbox.py
import os
import time
import json

LOG_FILE = "data_center.log"

SERVICES_STATUS = {
    "auth-service": "HEALTHY",
    "payment-gateway": "HEALTHY",
    "database-node-1": "HEALTHY",
    "web-frontend": "HEALTHY"
}

def initialize_sandbox():
    """Initializes clean state for the data center log file."""
    with open(LOG_FILE, "w") as f:
        f.write("[SYSTEM INIT] Data center monitoring active. All services operational.\n")

def trigger_simulated_fault(service_name: str, fault_type: str):
    """Simulates a failure in a specific data center component."""
    if service_name in SERVICES_STATUS:
        SERVICES_STATUS[service_name] = "CRITICAL_FAILURE"
        
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = ""
        
        if fault_type == "MEMORY_LEAK":
            log_entry = f"[{timestamp}] [ERROR] [node-04] Service '{service_name}' heap memory utilization at 98.4%. OutOfMemoryError: Java heap space terminated process.\n"
        elif fault_type == "CONNECTION_POOL_EXHAUSTION":
            log_entry = f"[{timestamp}] [CRITICAL] [db-cluster-1] Service '{service_name}' max connection limit (200/200) reached. SQLSTATE[08004] Too many connections.\n"
        else:
            log_entry = f"[{timestamp}] [ERROR] [{service_name}] Unhandled exception: Process exited with status code 139 (Segmentation fault).\n"
            
        with open(LOG_FILE, "a") as f:
            f.write(log_entry)
            
        return {"status": "FAULT_TRIGGERED", "service": service_name, "fault": fault_type}
    return {"status": "UNKNOWN_SERVICE"}

def read_latest_logs(lines: int = 10) -> str:
    """Reads the last N lines from the data center log file."""
    if not os.path.exists(LOG_FILE):
        return "Log file not found."
    
    with open(LOG_FILE, "r") as f:
        all_lines = f.readlines()
        return "".join(all_lines[-lines:])

def get_service_status(service_name: str):
    """Returns the service's current status, or None if it doesn't exist."""
    return SERVICES_STATUS.get(service_name)

def restart_service(service_name: str) -> str:
    """Simulates restarting a service container."""
    if service_name in SERVICES_STATUS:
        SERVICES_STATUS[service_name] = "HEALTHY"
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        
        with open(LOG_FILE, "a") as f:
            f.write(f"[{timestamp}] [INFO] [orchestrator] Service '{service_name}' successfully restarted and passed health check.\n")
            
        return f"SUCCESS: Service '{service_name}' restarted and healthy."
    return f"ERROR: Service '{service_name}' does not exist."

if __name__ == "__main__":
    initialize_sandbox()
    print("Sandbox initialized successfully!")
    print(trigger_simulated_fault("auth-service", "MEMORY_LEAK"))
    print("\n--- Current Logs ---")
    print(read_latest_logs(5))