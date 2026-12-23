import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """💾 <b>AntiCensor v5.6.48-OTA: ИГРАЕМ С КЭША, А НЕ СО СТРИМА</b> ⚡️

══════════════════════════════
🔍 <b>ПРОВЕРИЛ SOUNDCLOUD — API И CDN РАБОТАЮТ НОРМАЛЬНО</b>
• Сайт 200, свежий client_id получен, resolve 200, плейлист 200, сегменты качаются 200.
• Проблема не в SoundCloud.

══════════════════════════════
🐞 <b>В ЧЁМ БЫЛО ДЕЛО:</b>
• При включённом интернете приложение играло СЕТЕВОЙ поток SoundCloud.
• На iOS этот стрим стартует, играет ~1 секунду и встаёт — а с локального файла всё нормально.
• Плюс у AVPlayer было отключено ожидание буфера на быстрой сети — это давало тот же эффект «1 сек и стоп».

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 💾 <b>Скачанный файл всегда важнее потока</b>
   • Если трек уже в локальном кэше — играем с диска, даже когда интернет включён.

2. ⏱ <b>AVPlayer всегда ждёт минимальный буфер</b>
   • Отключение «ожидания буфера» больше не используется.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.48-OTA, Build 2026112146) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.48-OTA, Build 2026112146)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
