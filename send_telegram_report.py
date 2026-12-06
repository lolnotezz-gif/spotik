import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⏱ <b>AntiCensor v5.6.33-OTA: СТАРТ С ПОЗИЦИИ SPOTIFY, БЕЗ ПРЫЖКОВ</b> ⚡️

══════════════════════════════
🐞 <b>ПРИЧИНА:</b>
• Spotify начинал трек не с 0 (например, с 0:31), а наша замена всегда стартовала с нуля.
• Следующий тик синхронизации видел расхождение и перематывал замену вперёд — выглядело как «само перемотало на 0:31».
• Плюс состояние «играет» не выставлялось сразу → замена стояла на паузе, но позицию ей всё равно двигали.

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>

1. ▶️ <b>Старт с реальной позиции</b>
   • Замена начинает играть ровно с той секунды, на которой стоит Spotify.

2. ⏸ <b>Пауза больше не «тащится»</b>
   • Пока наш плеер на паузе, автосинхронизация позиции не выполняется.
   • Пришёл rate > 0 — сразу считаем, что играет.

3. 🛡 Защиты от ложного нуля и смены URL (из 5.6.32) остаются.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.33-OTA, Build 2026112131) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.33-OTA, Build 2026112131)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
