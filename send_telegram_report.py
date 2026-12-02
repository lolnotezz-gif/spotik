import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🔧 <b>AntiCensor v5.6.25-OTA: ЗАМЕНЫ БОЛЬШЕ НЕ СЛЕТАЮТ + ПАУЗА РАБОТАЕТ</b> ⚡️

══════════════════════════════
🐞 <b>1. ПОЧЕМУ СЛЕТАЛА ЗАМЕНА</b>

• При удалении трека блокировка («гробница») ставилась и на ГОЛОЕ НАЗВАНИЕ песни.
• Из-за этого у ВСЕХ треков с таким же названием замена вычищалась при каждом запуске.
• Именно поэтому «мальбек - монако» слетал после каждого перезахода.

✅ <b>Исправлено:</b>
• Если известен артист — название больше не блокируется.
• При сохранении замены блокировка снимается и с названия.
• Одноразовая чистка убирает старые «гробницы» на голые названия — слетевшие замены вернутся после переустановки.

══════════════════════════════
🎵 <b>2. ПАУЗА ПРИ ЗАМЕНЕ MP3 С ТЕЛЕФОНА</b>

• Раньше после выбора файла принудительно включалось воспроизведение — трек играл даже при паузе в Spotify.
• Теперь состояние паузы уважается: Spotify на паузе → замена тоже стоит.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.25-OTA, Build 2026112123) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.25-OTA, Build 2026112123)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
