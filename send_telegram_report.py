import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """↩️ <b>AntiCensor v5.6.46-OTA: ОТКАТ ЛОГИКИ ПАУЗЫ К РАБОЧЕЙ 5.6.37</b> ⚡️

══════════════════════════════
🛠 <b>ЧТО СДЕЛАНО:</b>
• Полностью удалены ВСЕ мои эксперименты с паузой из 5.6.41–5.6.45:
  захват rate, «сторож паузы», проверки positive-seen, сбросы на Play, блокировка по elapsed.
• Логика воспроизведения/паузы теперь ровно та же, что в 5.6.37 — версии, про которую ты писал «работает ахуенно».

══════════════════════════════
✅ <b>СОХРАНЕНО (всё, что не касается паузы):</b>
• живой client_id SoundCloud и автоподхват;
• адрес моста в меню и его проверка;
• замены с телефона сохраняются по любому URI;
• авто-подхват текста Spotify и т.д.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.46-OTA, Build 2026112144) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.46-OTA, Build 2026112144)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
