import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🎨 <b>AntiCensor v5.6.28-OTA: ТЕКСТ — ЦВЕТА, СКРОЛЛ, УПРАВЛЕНИЕ</b> ⚡️

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>

1. 👁 <b>Текст больше не невидимый</b>
   • Цвет неактивных строк подбирается под фон: на тёмной теме — светлый, на светлой — чёрный.
   • Активная строка всегда белая.

2. 📜 <b>Больше не дёргается</b>
   • Автоскролл срабатывает только когда активная строка выходит из «удобной» зоны, а не на каждой смене.
   • Убран лишний отступ снизу (та самая «полоска» под текстом).

3. ▶️ <b>Управление в редакторе синхронизации</b>
   • Добавлены «▶ Играть / ⏸ Пауза» и «−3 с / +3 с».
   • Теперь можно запустить трек, не выходя из редактора, и ставить метки.

4. 🎯 Автоподхват текста Spotify (из 5.6.27) и защита от чужого текста — на всех треках.

══════════════════════════════
💡 Синхронизация: AntiCensor → «🎚 Синхронизировать текст с треком» → ▶ Играть → «⏺ Отметить строку» → «💾 Сохранить и включить».

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.28-OTA, Build 2026112126) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.28-OTA, Build 2026112126)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
