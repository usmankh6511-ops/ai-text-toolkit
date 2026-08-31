"""
/api/summarize — POST { "text": "..." }
"""
import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

HF_TOKEN = os.environ.get("HF_TOKEN", "")
MODEL = "facebook/bart-large-cnn"
HF_URL = f"https://api-inference.huggingface.co/models/{MODEL}"


@app.route("/api/summarize", methods=["POST", "OPTIONS"])
def summarize():
    if request.method == "OPTIONS":
        return _cors(jsonify({}))

    data = request.get_json(force=True) or {}
    text = (data.get("text") or "").strip()[:3000]
    if not text:
        return _cors(jsonify({"error": "No text provided"})), 400
    if len(text.split()) < 25:
        return _cors(jsonify({"error": "Please paste at least ~25 words to summarize"})), 400

    headers = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}
    payload = {"inputs": text, "parameters": {"max_length": 120, "min_length": 25}}
    resp = requests.post(HF_URL, headers=headers, json=payload, timeout=25)

    if resp.status_code == 503:
        return _cors(jsonify({"error": "Model is warming up on Hugging Face, try again in a few seconds"})), 503
    if resp.status_code != 200:
        return _cors(jsonify({"error": resp.text})), resp.status_code

    result = resp.json()
    summary = result[0]["summary_text"] if isinstance(result, list) else result.get("summary_text", "")
    return _cors(jsonify({"summary": summary}))


def _cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return response
