import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⏸ <b>AntiCensor v5.6.31-OTA: ЗАМЕНЫ БОЛЬШЕ НЕ ВСТАЮТ НА ПАУЗУ САМИ</b> ⚡️

══════════════════════════════
🐞 <b>ПРИЧИНА:</b>
• Spotify на мгновение отдаёт rate=0 (буферизация, наш seek, реклама) — код принимал это за «пользователь нажал паузу» и ставил замену на паузу.
• Особенно часто на SoundCloud/локальных файлах — они буферизуются дольше.

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>

1. ⏱ <b>Защита от ложной паузы</b>
   • Пауза применяется только если Spotify держит rate=0 дольше 2 секунд.
   • Одиночный «провал» игнорируется, воспроизведение продолжается.

2. 🎯 <b>KVO ready-to-play</b>
   • Больше не оставляет плеер на паузе из-за устаревшего флага.

3. ▶️ Ручная пауза (кнопка в Spotify, локскрин, наушники) работает мгновенно, как раньше.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.31-OTA, Build 2026112129) прикреплён ниже!</b>

Установка: Sideloadly → Advanced Options → Inject dylib → этот файл → Start.

Версию можно проверить в редакторе синхронизации: там подзаголовок с версией."""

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.31-OTA, Build 2026112129)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
