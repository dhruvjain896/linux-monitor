def restart_service(ssh, service):
    return ssh.run(f"sudo systemctl restart {service}")

def cleanup_logs(ssh, days, dry_run=True):
    cmd = f"find /var/log -type f -mtime +{days} -delete"
    return ssh.run(cmd)

def cleanup_tmp(ssh, dry_run=True):
    cmd = "find /tmp -type f -mtime +2 -delete"
    return ssh.run(cmd)

def free_memory(ssh, dry_run=True):
    cmd = "sync && echo 3 | sudo tee /proc/sys/vm/drop_caches"
    return ssh.run(cmd)

def free_cpu(ssh, settings):
    cpu_threshold = settings["thresholds"]["cpu"]
    cmd = (
        f"ps -eo stat,ppid | awk '$1==\"Z\" {{print $2}}' | xargs -r kill -9 && "
        f"ps -eo pid,pcpu --no-headers | awk '$2 > {cpu_threshold} {{print $1}}' | xargs -r kill -9"
    )
    return ssh.run(cmd)
