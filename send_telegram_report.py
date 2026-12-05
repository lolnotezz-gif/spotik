import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """📝 <b>AntiCensor v5.6.26-OTA: ТЕКСТ КАК В SPOTIFY + ПРАВКА СТРОК</b> ⚡️

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>

1. ⌨️ <b>Клавиатура в редакторе текста</b>
   • Раньше она перекрывала кнопки и её нельзя было убрать.
   • Теперь: тап по пустому месту, кнопка «▼ Готово» или потянуть текст вниз — клавиатура скрывается.

2. 🎨 <b>Цвета как в Spotify</b>
   • Неактивные строки — чёрные, активная — белая.
   • Шрифт остался Spotify-овский (bold).

3. 🎯 <b>Текст больше не путается между треками</b>
   • Ключ кэша теперь включает URI + название + артиста.
   • При смене трека текст перезагружается, старый не «прилипает».

4. ✂️ <b>Ручная правка строк в редакторе синхронизации</b>
   • Долгое нажатие на строку → «Разбить на две строки» или «Слить с предыдущей».
   • Так можно починить любую «кашу», не переписывая весь текст.

══════════════════════════════
💡 Как синхронизировать: AntiCensor → «🎚 Синхронизировать текст с треком» → включаешь трек → «⏺ Отметить строку» на каждой строке → «💾 Сохранить и включить».

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.26-OTA, Build 2026112124) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.26-OTA, Build 2026112124)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
