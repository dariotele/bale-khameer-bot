import logging
import os
import time

import requests

TOKEN = os.environ["BALE_BOT_TOKEN"]
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}"
TRIGGER = "بگو خمیر"
REPEAT_COUNT = 100
MESSAGE_COUNT = 5
COOLDOWN_SECONDS = 30
SEND_INTERVAL_SECONDS = 1

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
session = requests.Session()
last_triggered = {}


def api_call(method, *, params=None, json=None, timeout=35):
    response = session.request(
        "POST" if json is not None else "GET",
        f"{BASE_URL}/{method}",
        params=params,
        json=json,
        timeout=timeout,
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(data.get("description", f"Bale API error: {method}"))
    return data.get("result")


def send_message(chat_id, text):
    return api_call(
        "sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=20,
    )


def handle_update(update):
    message = update.get("message") or update.get("edited_message")
    if not message:
        return

    # Ignore messages sent by bots, including this bot.
    sender = message.get("from") or {}
    if sender.get("is_bot"):
        return

    text = (message.get("text") or "").strip()
    if text != TRIGGER:
        return

    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    if chat_id is None:
        return

    now = time.monotonic()
    previous = last_triggered.get(chat_id, 0)
    if now - previous < COOLDOWN_SECONDS:
        logging.info("Cooldown active for chat %s; trigger ignored.", chat_id)
        return

    # Set cooldown before sending, so simultaneous triggers cannot start
    # multiple batches in the same chat.
    last_triggered[chat_id] = now
    batch_text = " ".join(["خمیر"] * REPEAT_COUNT)

    logging.info("Trigger received in chat %s; sending 5 messages.", chat_id)
    for index in range(MESSAGE_COUNT):
        try:
            send_message(chat_id, batch_text)
            logging.info("Sent message %s/%s to chat %s.", index + 1, MESSAGE_COUNT, chat_id)
        except Exception:
            logging.exception("Could not send message %s to chat %s.", index + 1, chat_id)
            break

        if index < MESSAGE_COUNT - 1:
            time.sleep(SEND_INTERVAL_SECONDS)


def main():
    logging.info("Bale Khameer bot is starting.")
    # Remove any old webhook so long polling can receive updates.
    try:
        api_call("deleteWebhook", json={"drop_pending_updates": False})
    except Exception:
        logging.exception("Could not delete an existing webhook; continuing.")

    offset = None
    while True:
        try:
            params = {"timeout": 25}
            if offset is not None:
                params["offset"] = offset

            updates = api_call("getUpdates", params=params, timeout=35) or []
            for update in updates:
                update_id = update.get("update_id")
                if update_id is not None:
                    offset = update_id + 1
                try:
                    handle_update(update)
                except Exception:
                    logging.exception("Error while handling update %s.", update_id)
        except requests.RequestException:
            logging.exception("Network error while polling Bale; retrying shortly.")
            time.sleep(3)
        except Exception:
            logging.exception("Unexpected polling error; retrying shortly.")
            time.sleep(3)


if __name__ == "__main__":
    main()
