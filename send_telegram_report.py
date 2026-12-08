import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🚀 <b>AntiCensor v5.6.39-OTA: SOUNDCLOUD БЕЗ СЕРВЕРА ВООБЩЕ</b> ⚡️

══════════════════════════════
💡 <b>ЧТО ВЫЯСНИЛОСЬ:</b>
• SoundCloud из РФ доступен напрямую: сайт, API и CDN отвечают.
• Ломалось из-за протухшего client_id: API отдавал 401, и приложение уходило на Render — а тот сейчас лежит (503).
• Render приостановлен из-за лимита 5 ГБ трафика — карту привязывать не нужно, сервер больше не требуется.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 🔑 <b>Живой client_id</b>
   • Приложение само соскабливает актуальный ключ с soundcloud.com.
   • Кэш на час, автообновление раз в час и при 401/403.

2. 🎧 <b>Прямой резолв и плеер</b>
   • Трек разрешается через api-v2 и играет прямо с CDN SoundCloud.
   • Облачный мост больше не нужен для SC.

3. 🌐 Адрес моста остаётся в меню (на случай своих задач).

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.39-OTA, Build 2026112137) прикреплён ниже!</b>

Установка: Sideloadly → Advanced Options → Inject dylib → этот файл → Start.

⚠️ Замены с телефона (файлы) переустановка Sideloadly всё равно стирает — это ограничение iOS. Обычный перезапуск их больше не теряет."""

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.39-OTA, Build 2026112137)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
