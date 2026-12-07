import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🐕 <b>AntiCensor v5.6.34-OTA: СТОРОЖ ВОЗОБНОВЛЯЕТ ЗВУК, ОТКАТЫ УБРАНЫ</b> ⚡️

══════════════════════════════
🐞 <b>ЧТО БЫЛО:</b>
• Замена иногда вставала сама (ложная пауза/буферизация) — и оставалась стоять.
• Автосинхронизация могла перемотать НАЗАД, в том числе в начало трека.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 🐕 <b>Сторож каждые 250 мс</b>
   • Если позиция Spotify едет вперёд, а наша замена стоит — она автоматически возобновляется.
   • Если ты сам нажал паузу (локскрин/наушники) — сторож не мешает.

2. ⏪ <b>Автосинхронизация только вперёд</b>
   • Корректировки назад полностью убраны — трек больше не откатывает в начало.
   • Твои перемотки (ползунок, тап по строке текста) работают как раньше.

3. 🛡 Защиты от ложного нуля и старт с позиции Spotify (5.6.32–5.6.33) на месте.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.34-OTA, Build 2026112132) прикреплён ниже!</b>

Установка: Sideloadly → Advanced Options → Inject dylib → этот файл → Start.

Версия видна в редакторе синхронизации в подзаголовке."""

def send_report(dylib_path):
    print("Posting report to Telegram...")
    msg_payload = {
        "chat_id": CHAT_ID,
        "text": SUMMARY_TEXT,
        "parse_mode": "HTML"
    }

    r_msg = requests.post(f"{API_BASE}/sendMessage", json=msg_payload)
    print("sendMessage status:", r_msg.status_code, r_msg.json().get("ok"))

    if os.path.exists(dylib_path):
        print(f"Uploading {dylib_path} ({os.path.getsize(dylib_path)} bytes)...")
        with open(dylib_path, "rb") as f:
            files = {"document": ("AntiCensor.dylib", f, "application/octet-stream")}
            data = {
                "chat_id": CHAT_ID,
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.34-OTA, Build 2026112132)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
