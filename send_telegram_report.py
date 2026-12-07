import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """↩️ <b>AntiCensor v5.6.37-OTA: ОТКАТ PLAYBACK-КОДА К РАБОЧЕЙ ВЕРСИИ</b> ⚡️

══════════════════════════════
🛠 <b>ЧТО СДЕЛАНО:</b>
• Полностью вернул логику воспроизведения к состоянию 5.6.30.
• Убраны все мои эксперименты 5.6.31–5.6.36: сторож, детектор перемоток, дебаунс паузы.

══════════════════════════════
✅ <b>ЧТО ДОЛЖНО РАБОТАТЬ КАК РАНЬШЕ:</b>
1. ⏸ Пауза по кнопке — работает.
2. 👆 Тап по строке текста в Spotify — перематывает.
3. ⏪ Никаких «перематывает каждые 2 секунды на паузе».

══════════════════════════════
🔍 <b>ПРО СЛУЧАЙНЫЕ ОСТАНОВКИ:</b>
• Это отдельный баг, который был и раньше. Больше не правлю его наугад —
  сначала добавлю журнал событий (пауза/сик/перезапуск) и по нему найду причину.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.37-OTA, Build 2026112135) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.37-OTA, Build 2026112135)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
