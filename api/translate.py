"""
/api/translate — POST { "text": "..." }
"""
import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

HF_TOKEN = os.environ.get("HF_TOKEN", "")
MODEL = "Helsinki-NLP/opus-mt-en-ur"
HF_URL = f"https://api-inference.huggingface.co/models/{MODEL}"


@app.route("/api/translate", methods=["POST", "OPTIONS"])
def translate():
    if request.method == "OPTIONS":
        return _cors(jsonify({}))

    data = request.get_json(force=True) or {}
    text = (data.get("text") or "").strip()[:800]
    if not text:
        return _cors(jsonify({"error": "No text provided"})), 400

    headers = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}
    resp = requests.post(HF_URL, headers=headers, json={"inputs": text}, timeout=25)

    if resp.status_code == 503:
        return _cors(jsonify({"error": "Model is warming up on Hugging Face, try again in a few seconds"})), 503
    if resp.status_code != 200:
        return _cors(jsonify({"error": resp.text})), resp.status_code

    result = resp.json()
    translated = result[0]["translation_text"] if isinstance(result, list) else result.get("translation_text", "")
    return _cors(jsonify({"translated": translated}))


def _cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return response
