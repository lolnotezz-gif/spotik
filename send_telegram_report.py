import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🔎 <b>AntiCensor v5.6.54-OTA: РАЗБОР ТВОЕГО ЛОГА + ФИКС ПАУЗЫ</b> ⚡️

══════════════════════════════
📊 <b>ЧТО ВИДНО В ЛОГЕ:</b>
• Ты нажал Play на «Холодное оружие» — Spotify отдал rate=1, позиция 0.0→0.3.
• Через ~0.3 сек пришёл <b>rate=0 pos=0.3</b> — это была ТВОЯ пауза (трек только начался, позиция меньше 1 сек).
• Наш фильтр «пауза засчитывается только если позиция &gt; 1 сек» её ПРОИГНОРИРОВАЛ — поэтому трек продолжал играть. Это и была причина «пауза не работает».

══════════════════════════════
✅ <b>ЧТО ИСПРАВЛЕНО:</b>
• Нажатие на любую кнопку плеера внизу экрана запоминается; если сразу после этого Spotify прислал rate=0 — это пауза, даже если позиция меньше секунды.
• Пауза с локскрина/наушников теперь не отменяется приходящими rate=1 от Spotify (наш плеер не возобновляется сам).
• Кнопки Play/Pause в приложении теперь ставят/снимают тот же флаг паузы.

══════════════════════════════
📋 <b>ПРОВЕРЬ:</b>
1. Установи 5.6.54.
2. Нажми Pause в приложении, на локскрине и в наушниках — трек должен остановиться и остаться на паузе.
3. Нажми Play — должен продолжить.
4. Если снова где-то стопнется сам — AntiCensor → «🐞 Отправить лог (диагностика)» (в логе теперь есть TRACK CHANGE / START / STOP).

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.54-OTA, Build 2026112152) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.54-OTA, Build 2026112152)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
