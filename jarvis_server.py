from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
import io
import os
import subprocess

import psutil
import pyautogui

app = Flask(__name__)
CORS(app)

TOKEN = "seu-token-secreto"  # troque por uma senha sua


def check_auth(req):
    auth = req.headers.get("Authorization", "")
    return auth == f"Bearer {TOKEN}"


@app.route("/ping")
def ping():
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    return jsonify({"status": "ok"})


@app.route("/command", methods=["POST"])
def command():
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401

    cmd = request.json.get("command", "").lower()

    if "youtube" in cmd:
        subprocess.Popen(["start", "https://youtube.com"], shell=True)
        return jsonify({"reply": "YouTube aberto."})

    if "spotify" in cmd:
        subprocess.Popen(["start", "spotify:"], shell=True)
        return jsonify({"reply": "Spotify aberto."})

    if "bloquear" in cmd:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return jsonify({"reply": "PC bloqueado."})

    if "desligar" in cmd:
        os.system("shutdown /s /t 30")
        return jsonify({"reply": "PC desligando em 30 segundos."})

    if "reiniciar" in cmd:
        os.system("shutdown /r /t 30")
        return jsonify({"reply": "PC reiniciando em 30 segundos."})

    if "cancelar" in cmd:
        os.system("shutdown /a")
        return jsonify({"reply": "Desligamento cancelado."})

    if "print" in cmd or "screenshot" in cmd or "tela" in cmd:
        return screenshot_route()

    if "status" in cmd:
        return status()

    if "falar:" in cmd:
        text = cmd.split("falar:", 1)[1].strip().replace("'", "")
        os.system(
            "powershell -Command \"Add-Type -AssemblyName System.speech; "
            f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')\""
        )
        return jsonify({"reply": f"Falando: {text}"})

    return jsonify({"reply": f"Comando recebido: {cmd}"})


@app.route("/screenshot")
def screenshot_route():
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    img = pyautogui.screenshot()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return jsonify({"reply": "Tela capturada.", "image": b64})


@app.route("/status")
def status():
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    return jsonify({
        "reply": f"CPU: {psutil.cpu_percent(interval=0.5)}% | RAM: {psutil.virtual_memory().percent}% | Disco: {psutil.disk_usage('/').percent}%",
        "cpu": psutil.cpu_percent(interval=0.5),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage('/').percent,
    })


if __name__ == "__main__":
    print("JARVIS Server rodando em http://0.0.0.0:5000")
    print(f"Token: {TOKEN}")
    app.run(host="0.0.0.0", port=5000)
