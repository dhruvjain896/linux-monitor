from concurrent.futures import ThreadPoolExecutor, as_completed
from core.ssh_client import SSHClient, SSHConnectionError
from monitoring.cpu import get_cpu_usage
from monitoring.disk import get_disk_usage
from monitoring.memory import get_memory_usage
from core.logger import setup_logger
from storage.metrics_store import save_metrics
from remediation.rules import service_rule, threshold_rules
from alerts.alert_manager import send_alert
import os

logger = setup_logger()

def calculate_max_workers(servers_count, io_multiplier=4, hard_cap=32):
    cpu_count = os.cpu_count() or 1
    calculated = cpu_count * io_multiplier
    return min(calculated, servers_count, hard_cap)

def run_on_server(server, settings):
    ssh = SSHClient(
        server["name"],
        server["host"],
        server["user"],
        server["ssh_key"],
        server["sudo_password"],
        server["services"],
    )

    try:
        cpu = get_cpu_usage(ssh)
        disk = get_disk_usage(ssh)
        memory = get_memory_usage(ssh)

        logger.info(f"{server['name']} CPU={cpu}% Disk={disk}% Memory={memory}%")

        if cpu is not None and disk is not None and memory is not None:
            service_rule(ssh)
            threshold_rules(ssh, settings, cpu, memory, disk)    

        return {
            "server": server["name"],
            "cpu": cpu,
            "disk": disk,
            "memory": memory,
        }
    
    except SSHConnectionError as e:
        logger.error(f"{server['name']} skipped entire execution due to SSH failure: {e}")
        send_alert(settings, f"❌ {server['name']} SSH Failure")
        return {
            "server": server["name"],
            "cpu": None,
            "disk": None,
            "memory": None,
            "error": "SSH failure",
        }
    finally:
        ssh.close()


def run_parallel(servers, settings):
    max_workers = calculate_max_workers(len(servers))
    logger.info(f"Master Node: Using max_workers={max_workers}")
    results = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_server = {
            executor.submit(run_on_server, server, settings): server
            for server in servers
        }

        for future in as_completed(future_to_server):
            server = future_to_server[future]
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                logger.exception(f"{server['name']} crashed during execution: {e}")
                results.append({
                    "server": server["name"],
                    "cpu": None,
                    "disk": None,
                    "memory": None,
                    "error": "Unhandled exception",
                })

    save_metrics(results)
    return results

