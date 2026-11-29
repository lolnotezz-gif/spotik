import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⚡️ <b>AntiCensor v5.6.20-OTA: DYNAMIC ISLAND — ОБЛОЖКА ИЗ АЛЬБОМА УБРАНА НАСОВСЕМ</b> ⚡️

══════════════════════════════
🛠 <b>ПОЧЕМУ НЕ ПОМОГЛО В 5.6.19:</b>

• iOS держит последнюю обложку в Now Playing, если новую не передать.
• Мы просто перестали подставлять свою — но система продолжала показывать старую «Coll. of $hiT».

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО В 5.6.20:</b>

1. 🚫 <b>Удалена последняя точка подмены обложки</b>
   • Никакой альбомной обложки в Now Playing больше не ставится ни при каких условиях.

2. 🖼 <b>Теперь мы ВСЕГДА отдаём настоящую обложку текущего трека</b>
   • Если Spotify прислал свою — используем её.
   • Если нет — снимаем обложку прямо с экрана плеера (самый большой квадратный UIImageView) и кэшируем на трек.
   • Dynamic Island получает актуальную картинку, а не залипшую старую.

3. ⏱ Выравнивание таймлайна (с 5.6.18) сохранено.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.20-OTA, Build 2026112118) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.20-OTA, Build 2026112118)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
