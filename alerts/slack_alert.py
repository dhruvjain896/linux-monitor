import requests
import json

def send_slack_alert(webhook_url, message):
    payload = {
        "text": message
    }

    response = requests.post(
        webhook_url,
        data=json.dumps(payload),
        headers={"Content-Type": "application/json"}
    )

    return response.status_code == 200
