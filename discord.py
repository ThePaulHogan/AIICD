import json
import os
import requests

def sendWebhook(data, filePath):
    url = os.environ.get('AIICD_DISCORD_WEBHOOK_URL', False)
    if not url:
        print("No Discord webhook URL configured.")
        return None

    content = (
        "# Internal Cheat Detection Log (v0.8)\n\n"
        "## Details\n"
        "Cheat Type: Eulen Cheat\n"
        f"Confidence: {data['result']['prob_cheat'] * 100:.2f}%\n"
        f"Log ID: {data['id']}\n\n"
        "-# Please check the attached log file and the AIICD Database for more details.\n"
    )

    payload = {
        "username": "AIICD Experiments Log",
        "avatar_url": "https://github.com/ThePaulHogan.png?size=512",
        "content": content[:2000]
    }

    filename = os.path.basename(filePath)

    with open(filePath, "rb") as f:
        files = {
            "files[0]": (filename, f, "application/octet-stream")
        }
        form = {
            "payload_json": json.dumps(payload)
        }

        resp = requests.post(url, data=form, files=files)

    if resp.status_code >= 400:
        print("Webhook failed:", resp.status_code)
        print("Response text:", resp.text)
        try:
            print("Response json:", resp.json())
        except Exception:
            pass

    return resp.status_code

def sendMultiWebhook(data, filePath, playerTag):
    url = os.environ.get('AIICD_DISCORD_WEBHOOK_URL', False)
    if not url:
        print("No Discord webhook URL configured.")
        return None

    content = (
        "#Internal Cheat Detection Log (v0.8)\n\n"
        "## Details\n"
        "Cheat Type: Eulen Cheat\n"
        f"Player: {playerTag}\n"
        f"Confidence: {data['result']['prob_cheat'] * 100:.2f}%\n"
        f"Log ID: {data['id']}\n\n"
        "-# Please check the attached log file and the AIICD Database for more details.\n"
    )

    payload = {
        "username": "AIICD Experiments Log",
        "avatar_url": "https://github.com/ThePaulHogan.png?size=512",
        "content": content[:2000]
    }

    filename = os.path.basename(filePath)

    with open(filePath, "rb") as f:
        files = {
            "files[0]": (filename, f, "application/octet-stream")
        }
        form = {
            "payload_json": json.dumps(payload)
        }

        resp = requests.post(url, data=form, files=files)

    if resp.status_code >= 400:
        print("Webhook failed:", resp.status_code)
        print("Response text:", resp.text)
        try:
            print("Response json:", resp.json())
        except Exception:
            pass

    return resp.status_code