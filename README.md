linux-monitor — Distributed Linux monitoring & automated remediation

This repo is a small controller that connects to multiple Linux servers over SSH, collects CPU/memory/disk/service health, applies remediation rules when thresholds are breached, stores metrics, and sends alerts (Slack webhook by default).

Quick highlights
- Inventory-driven: `inventory/servers.yaml` lists servers and services to monitor.
- Config-driven: `config/settings.yaml` sets thresholds and cleanup/alert toggles.
- SSH orchestration via `paramiko`; remote commands executed by `core/ssh_client.SSHClient`.
- Concurrency: `core/executor` runs servers concurrently (thread pool) so a slow host doesn't block others.

Installation

1) Clone or download the repository and copy it to `/opt`:

```bash
sudo cp -r linux_project /opt/linux-monitor
cd /opt/linux-monitor
```

2) Install dependencies:

```bash
sudo pip install -r requirements.txt
```

3) Create required directories and set permissions:

```bash
sudo mkdir -p /var/log/linux-monitor
sudo mkdir -p /var/lib/linux-monitor/reports
sudo mkdir -p /var/lib/linux-monitor/data

# Set permissions for the monitor user
sudo chown -R root:root /opt/linux-monitor
sudo chown -R root:root /var/log/linux-monitor
sudo chown -R root:root /var/lib/linux-monitor
sudo chmod -R 750 /opt/linux-monitor
sudo chmod 644 /opt/linux-monitor/*.py
sudo chmod 755 /opt/linux-monitor/main.py
sudo chmod 750 /var/log/linux-monitor
sudo chmod 750 /var/lib/linux-monitor
```

5) Copy systemd unit files to system directory:

```bash
sudo cp linux-monitor.service /etc/systemd/system/
sudo cp linux-monitor.timer /etc/systemd/system/
sudo systemctl daemon-reload
```

6) Configure the monitoring (see Configuration section below)

7) Enable and start the timer:

```bash
sudo systemctl enable linux-monitor.timer
sudo systemctl start linux-monitor.timer
```

Development & testing

To run locally for development/testing:

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 main.py
```

Systemd

- `linux-monitor.service` is configured as `Type=oneshot` and the timer triggers it every 5 minutes (see `linux-monitor.timer`).
- Ensure the service is running as a user with appropriate SSH key permissions. Edit the unit files if needed to run as a different user.
- Check timer status: `sudo systemctl status linux-monitor.timer`
- View service logs: `sudo journalctl -u linux-monitor.service -f`

Configuration

- Inventory: Edit `inventory/servers.yaml` and add server entries with `name`, `host`, `user`, `ssh_key`, `sudo_password`, and `services` list.
- Settings: Edit `config/settings.yaml` to configure `thresholds` (CPU/memory/disk limits), remediation toggles (`*_cleanup`), and Slack webhook settings under `alerts.slack`.

Example inventory entry:
```yaml
servers:
  - name: web-server-01
    host: 192.168.1.100
    user: sysadmin
    ssh_key: /opt/linux-monitor/keys/web-server.key
    sudo_password: your_sudo_password
    services:
      - nginx
      - postgresql
```

Example settings entry:
```yaml
thresholds:
  cpu_percent: 80
  memory_percent: 85
  disk_percent: 90

cleanup:
  cpu_cleanup: true
  memory_cleanup: true
  disk_cleanup: false

alerts:
  slack:
    enabled: true
    webhook_url: https://hooks.slack.com/services/YOUR_WEBHOOK_URL
```

Architecture & important patterns

- `core/ssh_client.SSHClient` encapsulates paramiko usage. It ensures a reusable connection per server via an internal connect/ensure pattern and centralizes sudo handling (`sudo -S -p ''` with stdin password piping).
- `core/executor.run_on_server()` performs the per-server workflow: collect metrics, run `remediation.rules.service_rule()` and `threshold_rules()`.
- `core/executor` supports concurrent execution so a slow or unreachable host won't block others.
- Monitoring modules in `monitoring/` call `ssh.run()` to execute shell commands and parse outputs (regex or split-based parsing). Returned metric values may be `None` if parsing fails.

Alerts & integrations

- Slack alerts are sent through `alerts/slack_alert.py` when `config/settings.yaml` enables them.
- `storage/metrics_store.py` persists metrics (JSON storage) under `storage/data/`.

Troubleshooting

- Authentication failed on SSH: ensure the `ssh_key` path is reachable by the process and that the public key is in the target host's `~/.ssh/authorized_keys`. The service runs with the permissions of the user specified in the systemd unit file.
- Paramiko and modern OpenSSH private keys: ensure `cryptography` is installed (listed in `requirements.txt`) or convert keys to an older PEM format if needed.
- If a host is slow, the executor runs other hosts concurrently; tune worker count in `core/executor.py`.
- To debug, run `python3 main.py` locally with the same `inventory/` and `config/` to test configuration before deploying to systemd.