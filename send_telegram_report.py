import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⚡️ <b>AntiCensor v5.6.18-OTA: ФИКС ОБЛОЖКИ И ВРЕМЕНИ НА ЛОКСКРИНЕ</b> ⚡️

══════════════════════════════
🛠 <b>ЧТО БЫЛО:</b>

1. 🖼 <b>Чужая обложка на локскрине</b>
   • После любого трека из встроенного альбома мы вписывали в Now Playing обложку «Coll. of $hiT» и больше её не убирали.
   • iOS запоминает последнюю обложку, поэтому она прилипала ко всем следующим трекам (в приложении при этом была родная).

2. ⏱ <b>Время на локскрине и в приложении расходилось</b>
   • Локскрин берёт позицию из нашего плеера, а приложение — из движка Spotify.
   • Spotify заглушён по звуку, но продолжает идти своим таймлайном — набегало 5-10 секунд расхождения.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 🖼 <b>Обложка больше не липнет</b>
   • Запоминаем родную обложку, которую присылает сам Spotify.
   • Для обычных треков возвращаем её и удаляем наш альбом/обложку из Now Playing.
   • Альбомная обложка ставится ТОЛЬКО для треков из «Coll. of $hiT».

2. ⏱ <b>Таймлайн выравнивается автоматически</b>
   • Раз в 4 секунды сравниваем позицию движка Spotify с нашим плеером.
   • Расхождение больше 4 секунд → перематываем движок к нашей позиции.
   • Локскрин и полоса в приложении показывают одно и то же время.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.18-OTA, Build 2026112116) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.18-OTA, Build 2026112116)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
