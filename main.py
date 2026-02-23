from flask import Flask, request, jsonify
import random
import json
import requests
import os

app = Flask(__name__)

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")

WORDS_FILE = "words.json"


def load_words():
    with open(WORDS_FILE, "r") as f:
        return json.load(f)


def save_words(words):
    with open(WORDS_FILE, "w") as f:
        json.dump(words, f)


def send_message(channel, text):
    requests.post(
        "https://slack.com/api/chat.postMessage",
        headers={
            "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
            "Content-Type": "application/json"
        },
        json={
            "channel": channel,
            "text": text
        }
    )

@app.route("/generate", methods=["POST"])
def generate():
    channel_id = request.form.get("channel_id")

    words = load_words()
    if not words:
        return jsonify({"text": "Word list is empty."})

    word = random.choice(words)
    send_message(channel_id, word)

    return "", 200

@app.route("/editwords", methods=["POST"])
def edit_words():
    text = request.form.get("text")
    words = load_words()

    parts = text.split()
    if not parts:
        return jsonify({"text": "Usage: add/remove/list <word>"})

    command = parts[0]

    if command == "add" and len(parts) > 1:
        word = parts[1]
        words.append(word)
        save_words(words)
        return jsonify({"text": f"Added '{word}'."})

    elif command == "remove" and len(parts) > 1:
        word = parts[1]
        if word in words:
            words.remove(word)
            save_words(words)
            return jsonify({"text": f"Removed '{word}'."})
        return jsonify({"text": "Word not found."})

    elif command == "list":
        return jsonify({"text": "\n".join(words)})

    return jsonify({"text": "Invalid command."})

if __name__ == "__main__":
    app.run(port=3000)