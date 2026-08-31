"""
/api/sentiment — POST { "text": "..." }
Calls Hugging Face's hosted Inference API (no local model download,
so this stays tiny and fits Vercel's serverless limits).
"""
import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

HF_TOKEN = os.environ.get("HF_TOKEN", "")
MODEL = "distilbert-base-uncased-finetuned-sst-2-english"
HF_URL = f"https://api-inference.huggingface.co/models/{MODEL}"


@app.route("/api/sentiment", methods=["POST", "OPTIONS"])
def sentiment():
    if request.method == "OPTIONS":
        return _cors(jsonify({}))

    data = request.get_json(force=True) or {}
    text = (data.get("text") or "").strip()[:1000]
    if not text:
        return _cors(jsonify({"error": "No text provided"})), 400

    headers = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}
    resp = requests.post(HF_URL, headers=headers, json={"inputs": text}, timeout=25)

    if resp.status_code == 503:
        return _cors(jsonify({"error": "Model is warming up on Hugging Face, try again in a few seconds"})), 503
    if resp.status_code != 200:
        return _cors(jsonify({"error": resp.text})), resp.status_code

    result = resp.json()
    # HF returns [[{"label": "POSITIVE", "score": 0.99}, {"label": "NEGATIVE", "score": 0.01}]]
    scores = result[0] if isinstance(result, list) else result
    best = max(scores, key=lambda x: x["score"])
    return _cors(jsonify({"label": best["label"], "score": round(best["score"], 4)}))


def _cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return response
