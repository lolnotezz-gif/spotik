import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """👆 <b>AntiCensor v5.6.36-OTA: ТАП ПО СТРОКЕ СНОВА СИНХРОНИЗИРУЕТ</b> ⚡️

══════════════════════════════
🐞 <b>ЧТО СЛОМАЛОСЬ В 5.6.35:</b>
• Я удалил автосинхронизацию целиком — и вместе с ней перестали подхватываться тапы по строкам в НАТИВНОМ тексте Spotify.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. 👆 <b>Разовое отслеживание перемоток</b>
   • Тап по строке в Spotify → наш плеер перематывается на её тайминг.
   • Работает и перетаскивание ползунка Spotify.

2. 🛡 <b>Без «догоняющего» цикла</b>
   • Скачок ловится только резкий (>2.5 сек) и только после стабильных тиков.
   • Обычное воспроизведение двигается на ~0.25 сек за тик — цикл не запускается.
   • Откаты в начало вернуться не могут.

3. 🐕 Сторож возобновляет остановившийся звук без смены позиции.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.36-OTA, Build 2026112134) прикреплён ниже!</b>

Установка: Sideloadly → Advanced Options → Inject dylib → этот файл → Start.

Версия видна в редакторе синхронизации в подзаголовке."""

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.36-OTA, Build 2026112134)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
