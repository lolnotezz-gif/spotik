import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🧩 <b>AntiCensor v5.6.30-OTA: РЕДАКТОР ПЕРЕСОБРАН, КАРТОЧКА ПОД SPOTIFY</b> ⚡️

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 📐 <b>Редактор синхронизации пересобран</b>
   • Раскладка пересчитывается на каждом layout-проходе: шапка, кнопки, список.
   • Текст физически не может оказаться под кнопками.
   • Кнопки «▶ Играть / −3 с / +3 с» поверх списка и получают тапы.

2. 🖤 <b>Карточка «Текст» как в Spotify</b>
   • Текст начинается сразу под заголовком (раньше был провал).
   • Активная строка чёрная, остальные чёрные с прозрачностью.
   • Плотнее межстрочный интервал, как в нативном плеере.

3. 🏷 <b>Проверка версии</b>
   • В подзаголовке редактора теперь видно версию: «… • v5.6.30-OTA».

══════════════════════════════
💡 Если после установки в редакторе версия НЕ v5.6.30 — установка не применилась (нужно переустановить dylib).

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.30-OTA, Build 2026112128) прикреплён ниже!</b>

Установка: Sideloadly → Advanced Options → Inject dylib → этот файл → Start."""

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.30-OTA, Build 2026112128)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
