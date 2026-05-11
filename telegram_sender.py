import requests


def send_telegram_message(bot_token: str, chat_id: str, text: str) -> dict:
    """
    Send a message using the Telegram Bot API.
    """
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()

    data = response.json()
    if not data.get("ok"):
        raise ValueError(f"Telegram API error: {data}")

    return data