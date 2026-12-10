#!/usr/bin/env python3
"""Discord Rich Presence для Spotify через локальный мост AntiCensor.

Зачем: штатная интеграция Spotify с Discord ходит через сервера Spotify и без VPN
то появляется, то пропадает. Этот скрипт ставит статус НАПРЯМУЮ в Discord через
локальный IPC (named pipe), поэтому VPN не нужен вообще.

Откуда берётся трек: расширение AntiCensor раз в 5 секунд шлёт его в локальный мост
(http://127.0.0.1:8989/api/np). Скрипт читает этот эндпоинт и обновляет статус.

Установка (один раз):
    pip install pypresence requests

Создать приложение Discord (один раз, бесплатно):
    1. https://discord.com/developers/applications -> New Application
    2. Имя любое (например, AntiCensor)
    3. Скопировать Application ID
    4. Положить его в %APPDATA%\\spicetify\\anticensor_discord.json:
           { "client_id": "123456789012345678" }
       или запускать с  --client-id 123456789012345678

Запуск:
    pythonw tools\\anticensor_discord_rpc.py
"""
import argparse
import json
import os
import sys
import time

BRIDGE = "http://127.0.0.1:8989/api/np"
CONFIG = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                      "spicetify", "anticensor_discord.json")


def load_client_id(cli_value=None):
    if cli_value:
        return str(cli_value).strip()
    try:
        with open(CONFIG, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        cid = str(cfg.get("client_id", "")).strip()
        if cid:
            return cid
    except Exception:
        pass
    return ""


def fetch_now_playing(url=BRIDGE):
    import requests
    try:
        r = requests.get(url, timeout=2.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        return None
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client-id", default=None)
    ap.add_argument("--bridge", default=BRIDGE)
    args = ap.parse_args()

    bridge_url = args.bridge

    client_id = load_client_id(args.client_id)
    if not client_id:
        print("Нет Discord Application ID.")
        print("1) https://discord.com/developers/applications -> New Application")
        print("2) Скопируй Application ID")
        print('3) Запиши в %s:  { "client_id": "ТВОЙ_ID" }' % CONFIG)
        print("   либо запусти:  python anticensor_discord_rpc.py --client-id ТВОЙ_ID")
        return 2

    try:
        from pypresence import Presence
    except ImportError:
        print("Нет pypresence. Установи:  pip install pypresence requests")
        return 3

    rpc = None
    last_key = None
    started_at = None

    def connect():
        nonlocal rpc
        rpc = Presence(client_id)
        rpc.connect()
        print("Discord IPC подключён")

    connect()

    while True:
        try:
            np = fetch_now_playing(bridge_url)
            if np and np.get("title"):
                key = (np.get("title"), np.get("artist"), bool(np.get("playing")))
                if key != last_key:
                    last_key = key
                    started_at = int(time.time() - float(np.get("position") or 0))
                    duration = float(np.get("duration") or 0)
                    activity = {
                        "details": str(np.get("title"))[:128],
                        "state": ("▶ " if np.get("playing") else "⏸ ") + str(np.get("artist") or "")[:120],
                        "large_text": "Spotify",
                    }
                    if duration > 0:
                        activity["start"] = started_at
                        if np.get("playing"):
                            activity["end"] = started_at + int(duration)
                    try:
                        rpc.update(**activity)
                    except Exception as e:
                        print("update failed:", e)
                        try:
                            connect()
                        except Exception:
                            pass
            time.sleep(3)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print("rpc loop error:", e)
            time.sleep(5)
            try:
                connect()
            except Exception:
                time.sleep(10)
    return 0


if __name__ == "__main__":
    sys.exit(main())
