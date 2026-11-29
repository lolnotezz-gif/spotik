import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🎚 <b>AntiCensor v5.6.22-OTA: КНОПКА СИНХРОНИЗАЦИИ ТЕПЕРЬ В ГЛАВНОМ МЕНЮ</b> ⚡️

══════════════════════════════
🔎 <b>ГДЕ ИСКАТЬ:</b>

Зажми обложку/название в Spotify → <b>⚡ AntiCensor</b> → в списке теперь есть
<b>«🎚 Синхронизировать текст с треком»</b> — сразу после пунктов замены.

══════════════════════════════
🛠 <b>ЧТО ИСПРАВЛЕНО:</b>

1. 📍 <b>Кнопка была спрятана</b>
   • Раньше она жила внутри «📝 Текст песни» и появлялась ТОЛЬКО если текст уже сохранён.
   • Теперь она в главном меню и видна всегда.

2. 📋 <b>Работает и без текста</b>
   • Нет текста — приложение попросит вставить его (или взять из буфера) и сразу откроет редактор.

3. 🎚 <b>Сам редактор (из 5.6.21)</b>
   • Играет трек → жмёшь «⏺ Отметить строку» на нужной строке → ей присваивается время.
   • «↶ Назад», «Пропустить ↷», тап по строке.
   • «💾 Сохранить и включить» → LRC с таймингами, караоке и перемотка по тапу работают.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.22-OTA, Build 2026112120) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.22-OTA, Build 2026112120)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
