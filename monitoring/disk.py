from core.logger import setup_logger

logger = setup_logger()

def get_disk_usage(ssh, mount="/"):
    try:
        output = ssh.run(f"df -h {mount} | tail -1")

        # Example: /dev/sda1  40G  30G  10G  75% /
        usage = output.split()[4].replace('%', '')
        return int(usage)
    
    except Exception as e:
        logger.warning(f"{ssh.name} Disk Usage info skipped due to SSH error: {e}")
        raise
