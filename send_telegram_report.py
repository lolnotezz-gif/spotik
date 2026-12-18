import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """▶️ <b>AntiCensor v5.6.43-OTA: ЗАМЕНА НЕ ВСТАЁТ ЧЕРЕЗ СЕКУНДУ ПОСЛЕ PLAY</b> ⚡️

══════════════════════════════
🐞 <b>ЧТО БЫЛО:</b>
• Ты открыл заменённый SC-трек и нажал Play, пока сам Spotify стоял на паузе.
• Spotify при этом отдаёт rate=0, и код принимал это за «пользователь нажал паузу» → через ~0.8–1 сек ставил замену на паузу.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>
• Пауза теперь засчитывается только если в этой сессии Spotify сначала реально играл (видели rate > 0).
• Если Spotify был на паузе при старте замены — rate=0 больше не считается паузой.
• Ручная пауза (после того как заиграло) работает как раньше.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.43-OTA, Build 2026112141) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.43-OTA, Build 2026112141)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
