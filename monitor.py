import os
import time

import requests

# Налаштування беремо зі змінних оточення (файл .env), а не з коду
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
URLS = [u.strip() for u in os.environ.get("URLS", "").split(",") if u.strip()]
INTERVAL = int(os.environ.get("CHECK_INTERVAL", "60"))


def send(text):
    """Надсилає повідомлення в Telegram через Bot API (метод sendMessage)."""
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": text},
            timeout=10,
        )
        if not r.ok:
            # Telegram відповів помилкою (наприклад, неправильний токен чи chat_id)
            print(f"Telegram відповів помилкою {r.status_code}: {r.text}", flush=True)
    except requests.RequestException as e:
        print(f"Помилка відправки в Telegram: {e}", flush=True)


def check(url):
    """Повертає (працює_чи_ні, коротке пояснення)."""
    try:
        r = requests.get(url, timeout=10)
        return r.status_code < 400, f"HTTP {r.status_code}"
    except requests.RequestException as e:
        return False, type(e).__name__


# Останній відомий стан кожного ресурсу: True — працює, False — ні.
# Потрібен, щоб надсилати повідомлення лише при ЗМІНІ стану, а не щохвилини.
last_state = {}

send(f"🤖 Моніторинг запущено: {len(URLS)} ресурс(и), перевірка кожні {INTERVAL} с")

while True:
    for url in URLS:
        up, info = check(url)
        prev = last_state.get(url)

        if not up and prev is not False:
            send(f"🔴 {url} недоступний ({info})")
        elif up and prev is False:
            send(f"🟢 {url} знову працює ({info})")

        last_state[url] = up
        print(f"{url}: {'UP' if up else 'DOWN'} ({info})", flush=True)

    time.sleep(INTERVAL)