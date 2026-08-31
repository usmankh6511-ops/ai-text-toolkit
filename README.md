# AI Text Toolkit

A simple, container-free web app — sentiment analysis, summarization, and
English→Urdu translation — built with plain HTML/CSS/JS on the frontend and
tiny Python serverless functions on the backend. No local ML models, no
Docker, no heavy dependencies: every AI call is proxied to Hugging Face's
hosted Inference API, which is why this fits comfortably inside Vercel's
free-tier serverless limits.

## Structure

```
ai-toolkit-vercel/
├── index.html / style.css / script.js   <- static frontend
├── api/
│   ├── sentiment.py    -> POST /api/sentiment
│   ├── summarize.py    -> POST /api/summarize
│   └── translate.py    -> POST /api/translate
├── requirements.txt     <- just flask + requests
├── vercel.json
└── .github/workflows/deploy.yml   <- auto-deploys to Vercel on every push to main
```

## Environment variable

Set `HF_TOKEN` (a free Hugging Face access token) as an environment variable
in your Vercel project settings, so the API functions can call the
Inference API without hitting the anonymous rate limit.
