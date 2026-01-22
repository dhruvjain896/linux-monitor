from core.logger import setup_logger

logger = setup_logger()

def get_memory_usage(ssh):
    try:
        output = ssh.run("free -m | grep Mem")

        parts = output.split()
        total = int(parts[1])
        used = int(parts[2])

        percent = (used / total) * 100
        return round(percent, 2)
    
    except Exception as e:
        logger.warning(f"{ssh.name} Memory Usage info skipped due to SSH error: {e}")
        raise

