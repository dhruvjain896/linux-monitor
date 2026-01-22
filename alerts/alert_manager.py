from alerts.slack_alert import send_slack_alert

def send_alert(settings, message):
    if settings["alerts"]["slack"]["enabled"]:
        send_slack_alert(
            settings["alerts"]["slack"]["webhook"],
            message
        )
