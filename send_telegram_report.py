import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⏸ <b>AntiCensor v5.6.51-OTA: ПАУЗА В ПРИЛОЖЕНИИ СНОВА ЛОВИТСЯ</b> ⚡️

══════════════════════════════
🛠 <b>ЧТО ИСПРАВЛЕНО:</b>
• Кнопка паузы в Spotify — это НЕ обязательно UIButton, поэтому прошлая попытка её не видела.
• Теперь ловим ЛЮБОЙ элемент управления в области плеера по подписи или идентификатору:
  Pause / Пауза / Play / Воспроизвести / play-pause.

══════════════════════════════
✅ <b>ЧТО ОСТАЛОСЬ:</b>
• rate=0 от Spotify больше НЕ ставит замену на паузу (это давало «стоп через секунду»).
• Локскрин / наушники / контроль-центр работают через системные команды.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.51-OTA, Build 2026112149) прикреплён ниже!</b>

Мне нужна одна деталь: ты жмёшь паузу ВНУТРИ приложения Spotify (нижняя панель) или на локскрине/наушниках? От этого зависит, какой обработчик чинить дальше."""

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.51-OTA, Build 2026112149)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
