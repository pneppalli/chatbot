# Simple OpenAI Chatbot

This small CLI chatbot connects to the OpenAI API and reads the API key from the `OPENAI_API_KEY` environment variable.

Prerequisites
- Python 3.8+
- An OpenAI API key

Install

In PowerShell:

```
python -m pip install -r requirements.txt
# set the key for the current session
$env:OPENAI_API_KEY = "sk-..."
```

Run (CLI)

```
python chatbot.py
```

Run (Web UI)

Start the FastAPI server with uvicorn:

```powershell
# from the chatbot directory
uvicorn app:app --host 0.0.0.0 --port 8000
```

Open http://localhost:8000 in your browser.

Run (Gradio UI)

Start the Gradio UI locally:

```powershell
python gradio_app.py
```

Then open http://127.0.0.1:7860 in your browser.

Expose to the public (quick, local): ngrok

1. Install ngrok and sign in.
2. Run ngrok to forward port 8000:

```powershell
ngrok http 8000
```

ngrok will print a public URL (https://...) that tunnels to your local server. Use that URL to access the chatbot from outside your machine.

Expose to the public (managed): Google Cloud Run (recommended for production)

- Containerize this app (small Dockerfile), push to a registry, and deploy to Cloud Run.
- Set the `OPENAI_API_KEY` as a secret or environment variable in the Cloud Run service.

You can change the model with `--model` for CLI, or pass `model` in the POST JSON for the web UI.

Notes
- The script prints a short interactive prompt. Type `exit` or press Ctrl-C to stop.
- Keep your API key secret. Consider using an OS-level secret store for production.
