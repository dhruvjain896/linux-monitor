import json
from datetime import datetime

def generate_report():
    date = datetime.now().strftime("%Y-%m-%d")
    path = f"/var/lib/linux-monitor/data/{date}.json"

    with open(path) as f:
        data = json.load(f)

    report = []
    report.append(f"Daily Server Health Report - {date}\n")

    for server in data:
        report.append(
            f"{server['server']} | CPU: {server['cpu']}% | Disk: {server['disk']}% | Memory: {server['memory']}%"
        )

    report_text = "\n".join(report)

    with open(f"/var/lib/linux-monitor/reports/{date}.txt", "w") as f:
        f.write(report_text)

    return report_text
