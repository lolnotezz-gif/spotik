import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🧨 <b>AntiCensor v5.6.35-OTA: АВТОСИНХРОНИЗАЦИЯ ПОЗИЦИИ УДАЛЕНА</b> ⚡️

══════════════════════════════
🐞 <b>ЧТО ПРОИСХОДИЛО:</b>
• Автосинхронизация подтягивала наш плеер к позиции Spotify.
• Когда плеер стоял, позиция Spotify уезжала вперёд — и каждые ~2 секунды выполнялся seek.
• Отсюда «откат в начало», остановка и «перематывает на стопе каждые 2 секунды».

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. ❌ <b>Автосинхронизация позиции удалена полностью</b>
   • Позицию задаёт только наш плеер. Spotify больше не может дёрнуть трек.

2. 🐕 <b>Сторож</b>
   • Если замена остановилась, а играть должна — возобновляет её.
   • Позицию при этом НЕ меняет: продолжает ровно с места остановки.

3. 👆 <b>Твои перемотки работают</b>
   • Тап по строке текста и ползунок обрабатываются отдельными хуками и не затронуты.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.35-OTA, Build 2026112133) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.35-OTA, Build 2026112133)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
