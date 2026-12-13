import os
import time

import requests

# Налаштування беремо зі змінних оточення (файл .env), а не з коду
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
URLS = [u.strip() for u in os.environ.get("URLS", "").split(",") if u.strip()]
INTERVAL = int(os.environ.get("CHECK_INTERVAL", "60"))

API = f"https://api.telegram.org/bot{TOKEN}"

# Останній відомий стан кожного ресурсу: True — працює, False — ні.
# Потрібен, щоб надсилати повідомлення лише при ЗМІНІ стану, а не щохвилини.
last_state = {}
last_info = {}
last_check_time = None  # коли завершилась остання перевірка (time.time())

# Номер наступного оновлення від Telegram, щоб не обробляти одну команду двічі
update_offset = None


def send(text):
    """Надсилає повідомлення в Telegram через Bot API (метод sendMessage)."""
    try:
        r = requests.post(
            f"{API}/sendMessage",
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


def run_checks():
    """Перевіряє всі ресурси й надсилає алерт, якщо стан змінився."""
    global last_check_time
    for url in URLS:
        up, info = check(url)
        prev = last_state.get(url)

        if not up and prev is not False:
            send(f"🔴 {url} недоступний ({info})")
        elif up and prev is False:
            send(f"🟢 {url} знову працює ({info})")

        last_state[url] = up
        last_info[url] = info
        print(f"{url}: {'UP' if up else 'DOWN'} ({info})", flush=True)

    last_check_time = time.time()


def status_text():
    """Формує відповідь на команду /status."""
    if not last_state:
        return "Ще не було жодної перевірки, спробуй за хвилину."
    lines = ["📊 Поточний стан:"]
    for url in URLS:
        up = last_state.get(url)
        icon = "🟢" if up else ("🔴" if up is False else "⚪")
        lines.append(f"{icon} {url} ({last_info.get(url, 'ще не перевірено')})")

    ago = int(time.time() - last_check_time)
    next_in = max(0, INTERVAL - ago)
    lines.append(f"\n🕒 Перевірено {ago} с тому, наступна перевірка через ~{next_in} с")
    return "\n".join(lines)


def handle_commands():
    """Читає нові повідомлення боту (метод getUpdates) і відповідає на /status."""
    global update_offset
    params = {"timeout": 5}
    if update_offset is not None:
        params["offset"] = update_offset
    try:
        r = requests.get(f"{API}/getUpdates", params=params, timeout=15)
        data = r.json()
    except (requests.RequestException, ValueError) as e:
        print(f"Помилка getUpdates: {e}", flush=True)
        time.sleep(5)
        return

    if not data.get("ok"):
        print(f"getUpdates відповів помилкою: {data}", flush=True)
        time.sleep(5)
        return

    for update in data["result"]:
        update_offset = update["update_id"] + 1
        message = update.get("message") or {}
        chat_id = str(message.get("chat", {}).get("id", ""))
        text = (message.get("text") or "").strip()

        # Відповідаємо тільки власнику бота, а чужі повідомлення ігноруємо
        if chat_id != str(CHAT_ID):
            continue
        if text.startswith("/status"):
            send(status_text())


send(f"🤖 Моніторинг запущено: {len(URLS)} ресурс(и), перевірка кожні {INTERVAL} с")

next_check = 0
while True:
    if time.time() >= next_check:
        run_checks()
        next_check = time.time() + INTERVAL
    handle_commands()