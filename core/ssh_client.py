import paramiko
from core.logger import setup_logger

logger = setup_logger()

class SSHConnectionError(Exception):
     """Raised when SSH connection or command execution fails."""

class SSHClient:
    def __init__(self, name, host, user, key_path, sudo_password, services=[], timeout=10):
        self.name = name
        self.host = host
        self.user = user
        self.key_path = key_path
        self.timeout = timeout
        self.services = services
        self.sudo_password = sudo_password
        self.client = None

    def _ensure_connection(self):
        if self.client:
            transport = self.client.get_transport()
            if transport and transport.is_active():
                return

        # (Re)connect
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            self.client.connect(
                hostname=self.host,
                username=self.user,
                key_filename=self.key_path,
                timeout=self.timeout
            )
            logger.info(f"{self.name} SSH connection established")

        except Exception as e:
            self.client = None
            logger.error(f"{self.name} SSH connection failed: {e}")
            raise SSHConnectionError(str(e)) from e

    def run(self, command):
        self._ensure_connection()
        try:
            use_sudo = self.sudo_password and "sudo" in command

            if use_sudo:
                command = command.replace(
                    "sudo",
                    "sudo -S -p ''",
                    1
                )

            stdin, stdout, stderr = self.client.exec_command(command, get_pty=True)

            if use_sudo:
                stdin.write(self.sudo_password + "\n")
                stdin.flush()

            output = stdout.read().decode().strip()
            error = stderr.read().decode().strip()

            if error:
                raise SSHConnectionError(error)

            return output

        except Exception as e:
            logger.error(f"{self.name} SSH execution failure: {e}")
            self.close()  # force reconnect next time
            raise SSHConnectionError(str(e)) from e

    def close(self):
        if self.client:
            self.client.close()
            self.client = None
            logger.info(f"{self.name} SSH connection closed")
