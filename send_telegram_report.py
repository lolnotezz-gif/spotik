import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🎚 <b>AntiCensor v5.6.40-OTA: КАЧЕСТВО + ГРОМКОСТЬ НА ПК</b> ⚡️

══════════════════════════════
🖥 <b>ПК (Spicetify):</b>

1. 🔊 <b>Громкость теперь регулируется</b>
   • Фоновый цикл каждые 350 мс перезаписывал значение ползунка старым — из-за этого громкость «не работала».
   • Зеркалирование убрано: ползунок Spotify напрямую управляет заменой.

2. 💎 <b>Качество звука</b>
   • Раньше мост брал ПЕРВЫЙ попавшийся транскодинг (часто 96k) и перекодировал в 192k MP3 — отсюда «шакальность».
   • Теперь выбирается лучший (aac_160k), сегменты HLS склеиваются БЕЗ перекодирования.
   • Проверено: файл 2.5 МБ, 2:05, AAC 160 kbps — как на мобилке.

3. 🔑 client_id моста сохраняется на диск (soundcloud.com периодически блокируется).

══════════════════════════════
📱 <b>iOS:</b>
• Рабочий client_id теперь не «протухает» по времени — используется последний успешный, обновляется в фоне и при 401.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.40-OTA, Build 2026112138) прикреплён ниже!</b>

Установка: Sideloadly → Advanced Options → Inject dylib → этот файл → Start.

⚠️ Перезапусти Spotify после установки — расширение ПК читается только при старте."""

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.40-OTA, Build 2026112138)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
