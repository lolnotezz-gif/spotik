import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⚡️ <b>AntiCensor v5.6.19-OTA: DYNAMIC ISLAND БОЛЬШЕ НЕ ПОКАЗЫВАЕТ ЧУЖУЮ ОБЛОЖКУ</b> ⚡️

══════════════════════════════
🛠 <b>ПРИЧИНА:</b>

• Треки, сохранённые в локальный кэш, играют с file:// — а мой код считал ЛЮБОЙ file:// треком из встроенного альбома.
• Из-за этого в Now Playing писалась обложка «Coll. of $hiT» и альбом, и Dynamic Island её показывал.

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>

1. 🖼 <b>Альбом определяется только по реальному треку</b>
   • Встроенный альбом = URI из списка или аудио с нашего /audio/. Всё остальное — обычный трек.
   • Локальный кэш SoundCloud больше НЕ считается альбомом.

2. 🧹 <b>Родная обложка больше не затирается</b>
   • Наша альбомная обложка заменяется обратно на родную от Spotify.
   • Если в Now Playing уже лежит родная — не трогаем её вообще.
   • Убрано «прилипание» после альбомных треков.

3. ⏱ Выравнивание таймлайна (из 5.6.18) осталось: локскрин и приложение показывают одинаковое время.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.19-OTA, Build 2026112117) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.19-OTA, Build 2026112117)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
