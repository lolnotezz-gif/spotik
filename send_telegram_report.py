import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """✂️ <b>AntiCensor v5.6.24-OTA: КАША ИЗ СТРОК ПОБЕЖДЕНА</b> ⚡️

══════════════════════════════
🐞 <b>ПОЧЕМУ 5.6.23 НЕ ПОМОГЛА:</b>

• В тексте не было ни точек, ни переносов — предложения шли подряд.
• Мой резак искал концы предложений (. ! ? …) и ничего не находил, поэтому оставалась одна простыня.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. ✂️ <b>Разбивка по заглавным буквам</b>
   • В текстах песен каждая строка почти всегда начинается с заглавной.
   • Режем перед заглавной, если перед ней буква/цифра (а не запятая).
   • Проверил на твоём тексте: было 1 полотно → стало 10 строк.

2. 📄 Многострочный редактор текста (из 5.6.23) — переносы при вставке сохраняются.
3. 🎚 Кнопка синхронизации в главном меню AntiCensor (из 5.6.22).

══════════════════════════════
💡 <b>ЧТО СДЕЛАТЬ:</b>
Просто открой «🎚 Синхронизировать текст с треком» заново — строки теперь отдельные, можно отмечать. Если какие-то строки всё равно склеятся, поправь текст в «📝 Текст песни» (теперь он многострочный).

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.24-OTA, Build 2026112122) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.24-OTA, Build 2026112122)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
