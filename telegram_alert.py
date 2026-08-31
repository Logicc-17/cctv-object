import logging

import requests

import config

logger = logging.getLogger(__name__)


def send_alert(message: str, snapshot_path: str = None):
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        logger.warning("Telegram not configured. Alert: %s", message)
        return

    api_url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}"

    try:
        if snapshot_path:
            with open(snapshot_path, "rb") as photo:
                resp = requests.post(
                    f"{api_url}/sendPhoto",
                    data={"chat_id": config.TELEGRAM_CHAT_ID, "caption": message},
                    files={"photo": photo},
                    timeout=10,
                )
        else:
            resp = requests.post(
                f"{api_url}/sendMessage",
                data={"chat_id": config.TELEGRAM_CHAT_ID, "text": message},
                timeout=10,
            )

        if resp.ok:
            logger.info("Telegram alert sent: %s", message)
        else:
            logger.error("Telegram API error %d: %s", resp.status_code, resp.text)
    except requests.RequestException as e:
        logger.error("Failed to send Telegram alert: %s", e)


def send_known_person_alert(name: str, snapshot_path: str = None):
    message = f"{name} is at your door"
    send_alert(message, snapshot_path)


def send_unknown_person_alert(snapshot_path: str = None):
    message = "New unrecognized person detected. Assign a name in the web dashboard."
    send_alert(message, snapshot_path)
