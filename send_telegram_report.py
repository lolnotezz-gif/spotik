import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """✅ <b>AntiCensor v5.6.50-OTA: УБРАЛ ПАУЗУ ПО RATE — ЗАМЕНА БОЛЬШЕ НЕ ВСТАЁТ</b> ⚡️

══════════════════════════════
🔍 <b>SOUNDCLOUD ПРОВЕРЕН — ОН НИ ПРИ ЧЁМ:</b>
• сайт 200, client_id получается, resolve 200, плейлист 200, сегменты 200.
• Дело было в Spotify: он шлёт playbackRate=0 для недоступных в регионе треков.
• Наш код принимал это за «пользователь нажал паузу» → замена вставала через секунду.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 🚫 <b>rate=0 больше НИКОГДА не ставит замену на паузу</b>
   • Убрал эту логику полностью — от неё были все «стоп через 1 секунду».

2. ⏸ <b>Пауза теперь ловится по кнопке</b>
   • Нажатие Play/Pause в нижней панели Spotify (по accessibilityLabel) переключает нашу замену.
   • Локскрин/наушники/контроль-центр работают как раньше.

3. Позиционные защиты и игра с локального кэша (5.6.47–5.6.48) остались.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.50-OTA, Build 2026112148) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.50-OTA, Build 2026112148)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
