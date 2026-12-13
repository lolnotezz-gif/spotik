import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """⏸ <b>AntiCensor v5.6.41-OTA: ПАУЗА СНОВА РАБОТАЕТ, ОТКАТЫ УБРАНЫ</b> ⚡️

══════════════════════════════
🐞 <b>ПОЧЕМУ БЫЛО ТАК ЖЕ, КАК 7 ДЕКАБРЯ:</b>
• Пауза ловилась только по одному сигналу от Spotify — и часто его не было, поэтому кнопка паузы «ничего не делала».
• Автосинхронизация позиции двигала плеер и НАЗАД — отсюда «откат на 2 секунды», в том числе на паузе.

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>

1. ⏸ <b>Честная пауза</b>
   • Берём настоящий playbackRate, который присылает Spotify (свои обновления отфильтрованы).
   • Если он держится на нуле дольше 0.8 сек — ставим на паузу и замену.
   • Кнопка паузы, локскрин и наушники работают.

2. ⏪ <b>Больше нет откатов</b>
   • Автосинхронизация исправляет только ВПЕРЁД.
   • Назад — лишь по твоему тапу по строке текста.

3. 🚫 <b>Никакого «сторожа»</b>
   • Он и ломал паузу в версиях 5.6.31–5.6.36 — больше его нет.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.41-OTA, Build 2026112139) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.41-OTA, Build 2026112139)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
