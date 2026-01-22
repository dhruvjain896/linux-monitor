from monitoring.services import are_services_active
from remediation.actions import restart_service, cleanup_logs, cleanup_tmp, free_memory, free_cpu
from monitoring.cpu import get_cpu_usage
from monitoring.memory import get_memory_usage
from monitoring.disk import get_disk_usage
from core.logger import setup_logger
from alerts.alert_manager import send_alert

logger = setup_logger()
alerts = []

def service_rule(ssh):
    service_map = are_services_active(ssh)
    for service in service_map:
        if service_map[service] == "inactive":
            restart_service(ssh, service)
            logger.warning(f"{ssh.name} {service} is inactive")
            alerts.append(f"⚠️ {ssh.name} {service} is inactive")
        else:
            logger.info(f"{ssh.name} {service} is running")

def threshold_rules(ssh, settings, cpu, memory, disk):
    cpu = get_cpu_usage(ssh)
    if cpu and cpu > settings["thresholds"]["cpu"]:
        logger.warning(f"{ssh.name} CPU={cpu}% High CPU Usage")
        alerts.append(f"⚠️ {ssh.name} CPU={cpu}% High CPU Usage")
        if not settings["cpu_cleanup"]["enabled"]:
            logger.warning(f"{ssh.name} CPU usage high, automatic CPU free disabled")
        else:
            free_cpu(ssh, settings)
            logger.info(f"{ssh.name} CPU free command executed")

    memory = get_memory_usage(ssh)
    if memory > settings["thresholds"]["memory"]:
        logger.warning(f"{ssh.name} Memory={memory}% High Memory Usage")
        alerts.append(f"⚠️ {ssh.name} Memory={memory}% High Memory Usage")
        if not settings["memory_cleanup"]["enabled"]:
            logger.warning(f"{ssh.name} Memory usage high, automatic memory free disabled")
        else:
            free_memory(ssh)
            logger.info(f"{ssh.name} Memory free command executed")

    disk = get_disk_usage(ssh)
    if disk > settings["thresholds"]["disk"]:
        logger.warning(f"{ssh.name} Disk={disk}% High Disk Usage")
        alerts.append(f"⚠️ {ssh.name} Disk={disk}% High Disk Usage")
        if not settings["disk_cleanup"]["enabled"]:
            logger.warning(f"{ssh.name} Disk usage high, automatic cleanup disabled")
        else:
            days = settings["disk_cleanup"]["max_log_age_days"]

            cleanup_logs(ssh, days)
            cleanup_tmp(ssh)

            logger.info(f"{ssh.name} Disk cleanup executed")

    for alert in alerts:
        send_alert(settings, alert)
