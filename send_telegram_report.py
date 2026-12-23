import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⏹ <b>AntiCensor v5.6.47-OTA: НУЛЕВАЯ ПОЗИЦИЯ SPOTIFY БОЛЬШЕ НЕ ТРОГАЕТ ЗАМЕНУ</b> ⚡️

══════════════════════════════
🐞 <b>ПОЧЕМУ С ИНТЕРНЕТОМ СТОПАЛО, А БЕЗ НЕГО НЕТ:</b>
• При включённом интернете Spotify регулярно присылает <b>rate=0 и elapsed=0</b> для треков, которые не может играть в регионе.
• Автосинхронизация видела «Spotify на 0, у нас 1 сек» → перематывала замену на 0. И снова: секунда — и на 0.
• Плюс rate=0 считался «паузой пользователя».
• Без интернета таких обновлений нет — поэтому кэш играл нормально.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 🛡 <b>Нулевую позицию не считаем позицией</b>
   • Если наша замена ушла дальше 1.5 сек, а Spotify прислал &lt;1.5 — игнорируем.

2. ⏸ <b>rate=0 без реальной позиции — не пауза</b>
   • Пауза засчитывается только когда у Spotify есть ненулевая позиция (или её нет в обновлении).

3. 🔄 <b>Автосинхронизация не работает, пока Spotify «на паузе»</b>
   • Пока Spotify отдаёт rate=0, его elapsed недостоверен.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.47-OTA, Build 2026112145) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.47-OTA, Build 2026112145)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
