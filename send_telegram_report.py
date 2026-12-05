import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🖤 <b>AntiCensor v5.6.29-OTA: КАРТОЧКА «ТЕКСТ» КАК В SPOTIFY + ФИКС КНОПОК</b> ⚡️

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>

1. 🎨 <b>Live-карточка «Текст»</b>
   • Активная строка — чёрная, остальные — чёрные с прозрачностью (как в нативном Spotify).
   • Шрифт Spotify Bold 20, одинаковый размер у всех строк.

2. 🔘 <b>Кнопки в редакторе синхронизации</b>
   • Больше не налезают на текст: под ними непрозрачная полоса, список начинается ниже.
   • Кнопки подняты поверх списка — тапы доходят.
   • Если трек не играет, кнопка «▶ Играть» показывает подсказку прямо в редакторе.

3. 📜 Плавный автоскролл и адаптивные цвета (из 5.6.28).

══════════════════════════════
💡 Синхронизация: «🎚 Синхронизировать текст с треком» → ▶ Играть → «⏺ Отметить строку» → «💾 Сохранить и включить».

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.29-OTA, Build 2026112127) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.29-OTA, Build 2026112127)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
