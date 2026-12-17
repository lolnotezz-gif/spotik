import os
import requests

TOKEN = "9229103805:AAGg97RS7iF9qfkypwjxYUTHyt883ZZpTvM"
CHAT_ID = -1004210923223
API_BASE = f"https://api.telegram.org/bot{TOKEN}"

SUMMARY_TEXT = """🌐 <b>AntiCensor v5.6.42-OTA: ПРОВЕРКА АДРЕСА МОСТА ПОЧИНЕНА</b> ⚡️

══════════════════════════════
🐞 <b>ПОЧЕМУ БЫЛО 503:</b>
• Кнопка «Проверить» проверяла СТАРЫЙ сохранённый адрес (Render), а не тот, что ты вписал в поле.
• Render отвечает 503 — поэтому и показывало «мост недоступен».

══════════════════════════════
✅ <b>ЧТО СДЕЛАНО:</b>
• «Проверить» теперь проверяет и сохраняет именно введённый адрес.
• Введи http://192.168.1.121:8989 → «Проверить» → должно быть «✅ Мост отвечает».

══════════════════════════════
⚠️ <b>ЕСЛИ ПОСЛЕ ЭТОГО ТАЙМАУТ (код 0 / нет ответа):</b>
• Разреши Spotify доступ к локальной сети: Настройки → Конфиденциальность → Локальная сеть → Spotify = ВКЛ.
• Разреши порт 8989 в брандмауэре Windows (PowerShell от админа):
  New-NetFirewallRule -DisplayName "AntiCensor Bridge" -Direction Inbound -Protocol TCP -LocalPort 8989 -Action Allow -Profile Private
• Телефон и ПК должны быть в одной Wi-Fi.

══════════════════════════════
📦 <b>Файл AntiCensor.dylib (v5.6.42-OTA, Build 2026112140) прикреплён ниже!</b>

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
                "caption": "🚀 <b>AntiCensor.dylib (v5.6.42-OTA, Build 2026112140)</b>\nСтабильный звук + оффлайн-кэш после первого прослушивания",
                "parse_mode": "HTML"
            }
            r_doc = requests.post(f"{API_BASE}/sendDocument", data=data, files=files)
            print("sendDocument status:", r_doc.status_code, r_doc.json().get("ok"))
    else:
        print(f"Error: {dylib_path} not found!")

if __name__ == "__main__":
    dylib_path = os.path.join(os.path.dirname(__file__), "build_output", "AntiCensor.dylib")
    send_report(dylib_path)
