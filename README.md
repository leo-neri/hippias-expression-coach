# Hippias: Expression Coach

A Django app that helps people practice public speaking. It gives real-time feedback on facial expressions, attention and voice, right in the browser.

[Leia em português](README.pt-BR.md)

## What it does

- Tracks facial expressions from the webcam with MediaPipe.
- Analyzes voice in real time (PocketSphinx and librosa).
- Streams feedback over WebSockets (Django Channels) and updates the page with HTMX.
- Adds light gamification to keep practice going.
- Runs locally, so no video leaves the machine.

## Stack

Python, Django, Django Channels, HTMX, MediaPipe, OpenCV, PocketSphinx, librosa, NumPy.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

You need a webcam, a microphone and a browser with WebRTC.
