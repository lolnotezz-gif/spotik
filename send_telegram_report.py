import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🎚 <b>AntiCensor v5.6.21-OTA: РУЧНАЯ СИНХРОНИЗАЦИЯ ТЕКСТА</b> ⚡️

══════════════════════════════
✨ <b>ЧТО НОВОГО:</b>

1. 🎚 <b>Редактор синхронизации текста</b>
   • AntiCensor → «📝 Текст песни» → <b>«🎚 Синхронизировать текст вручную»</b>.
   • Играет трек, ты идёшь по строкам и жмёшь <b>«⏺ Отметить строку»</b> — строке присваивается текущее время.
   • Есть «↶ Назад» (снять метку), «Пропустить ↷», тап по строке чтобы выбрать её вручную.
   • «💾 Сохранить и включить» — текст сохраняется как LRC с таймингами.

2. 🎤 <b>Что это даёт</b>
   • Пропадает баннер «Синхронизация текста с музыкой пока не настроена».
   • Караоке подсвечивает строки по времени.
   • Тап по строке текста перематывает трек на её тайминг.

3. 💾 Синхронизация сохраняется и в облако (через сопряжение с ПК).

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.21-OTA, Build 2026112119) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.21-OTA, Build 2026112119)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
