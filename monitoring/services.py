def are_services_active(ssh):
    service_status = {}
    for service in ssh.services:
        cmd = f"systemctl is-active {service}"
        if ssh.run(cmd) == "active":
            service_status[service] = "active"
        else:
            service_status[service] = "inactive"
    return service_status