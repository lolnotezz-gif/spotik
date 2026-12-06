import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⏪ <b>AntiCensor v5.6.32-OTA: ТРЕКИ БОЛЬШЕ НЕ ОТКАТЫВАЮТСЯ В НАЧАЛО</b> ⚡️

══════════════════════════════
🐞 <b>ПРИЧИНА:</b>
• Spotify иногда на мгновение отдаёт позицию 0 (буферизация, реконнект, смена состояния).
• Код принимал это за «тап по строке текста» и перематывал замену в 0 — трек начинался заново.

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>

1. 🛡 <b>Защита от ложного нуля</b>
   • Позиции 0–2 сек игнорируются, если наша замена уже играет дальше 5 сек.
   • Порог «похоже на тап» поднят с 0.8 до 1.2 сек.

2. 🔁 <b>Смена ссылки на замену</b>
   • Если трек тот же, а URL замены обновился — воспроизведение продолжается с той же позиции, без перезапуска.

3. 🎵 <b>Мигание метаданных</b>
   • Если играет та же замена, перезапуск с нуля не происходит.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.32-OTA, Build 2026112130) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.32-OTA, Build 2026112130)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
