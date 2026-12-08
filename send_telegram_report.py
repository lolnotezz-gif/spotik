import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🔧 <b>AntiCensor v5.6.38-OTA: ЗАМЕНЫ С МОБИЛЫ НЕ СЛЕТАЮТ + АДРЕС МОСТА</b> ⚡️

══════════════════════════════
✅ <b>1. Замены с телефона больше не сбрасываются</b>
• Раньше замена сохранялась по URI только для <code>spotify:track:</code>.
• Локальные треки и SC-треки имеют другой URI — после перезапуска поиск по URI не находил запись, и замена «слетала».
• Теперь замена сохраняется под ЛЮБЫМ URI.

⚠️ Важно: переустановка приложения через Sideloadly стирает контейнер (папку с аудиофайлами) — это ограничение iOS, файл придётся загрузить заново. Обычный перезапуск приложения замену больше не теряет.

══════════════════════════════
🌐 <b>2. Адрес моста (для SoundCloud)</b>
• В меню AntiCensor появился пункт «🌐 Адрес моста (сервер)».
• Можно указать свой адрес и нажать «Проверить» — сразу покажет, отвечает ли мост.

══════════════════════════════
❗️ <b>ВАЖНО ПРО SOUNDCLOUD:</b>
• Облачный мост <code>spotik-in4b.onrender.com</code> сейчас отвечает <b>503</b> (сервис на Render остановлен/приостановлен).
• Пока мост лежит, замена с SoundCloud работать не может: телефон в РФ не достаёт API SoundCloud напрямую.
• Нужно зайти в панель Render и перезапустить сервис <b>anticensor-bridge</b> (или сделать редеплой). После этого SC заработает без обновления приложения.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.38-OTA, Build 2026112136) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.38-OTA, Build 2026112136)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
