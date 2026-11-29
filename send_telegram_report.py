import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """📝 <b>AntiCensor v5.6.23-OTA: ПОЧИНИЛ «КАШУ» ИЗ СТРОК ТЕКСТА</b> ⚡️

══════════════════════════════
🐞 <b>ПОЧЕМУ БЫЛО КАШЕЙ:</b>

• Текст вставлялся в ОДНОСТРОЧНОЕ поле ввода — iOS при вставке молча выкидывала переносы строк.
• В редактор синхронизации попадал один огромный абзац вместо строк.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 📄 <b>Новый многострочный редактор текста</b>
   • Полноэкранное поле (UITextView) — переносы строк сохраняются.
   • Кнопка «📋 Вставить из буфера» вставляет текст как есть, со всеми строками.

2. ✂️ <b>Умная разбивка уже сохранённого текста</b>
   • Если текст лежит одним абзацем — редактор сам режет его по концам предложений (. ! ? …).
   • Если и это не помогло — по словам на куски ~70 символов.
   • Строки больше не склеиваются в одну простыню.

3. 🎚 Редактор синхронизации (из 5.6.22) — кнопка в главном меню AntiCensor.

══════════════════════════════
💡 <b>ЧТО СДЕЛАТЬ С ТЕКУЩИМ ТРЕКОМ:</b>
Открой «📝 Текст песни» → «✏️ Редактировать текст» → «📋 Вставить из буфера» заново (теперь переносы сохранятся) → сохранить → открыть синхронизацию.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.23-OTA, Build 2026112121) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.23-OTA, Build 2026112121)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
