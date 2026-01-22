import re
from core.logger import setup_logger

logger = setup_logger()

def get_cpu_usage(ssh):
    try:
        output = ssh.run("top -bn1 | grep 'Cpu(s)'")

        # Example line:
        # Cpu(s):  7.5%us,  2.3%sy,  0.0%ni, 89.7%id
        match = re.search(r'(\d+\.\d+)\s*id', output)

        if not match:
            logger.warning(f"{ssh.name} CPU output format unexpected")
            return None

        idle = float(match.group(1))
        usage = 100 - idle
        return round(usage, 2)
    
    except Exception as e:
        logger.warning(f"{ssh.name} CPU Usage info skipped due to SSH error: {e}")
        raise
        