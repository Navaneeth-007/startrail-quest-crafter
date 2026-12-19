"""Small HTTP boundary. State belongs to one application instance."""
import os
from collections import deque
from dataclasses import asdict
from random import Random
from threading import Lock

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from .generator import InvalidQuest, QuestGenerator
from .narrator import narrate
from .worlds import WORLDS


def serialize(quest):
    return {**asdict(quest), "quest": quest.description}


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 4096
    app.config["OLLAMA_MODEL"] = os.getenv("OLLAMA_MODEL", "").strip()
    generator = QuestGenerator()
    recent = deque(maxlen=5)
    history_lock = Lock()

    @app.after_request
    def headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
        )
        if response.is_json:
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(RequestEntityTooLarge)
    def payload_too_large(_):
        return jsonify(error="Request body must be 4 KiB or smaller."), 413

    @app.get("/")
    def studio():
        # Opening the editor should never count as a generation.
        example = QuestGenerator(Random(0)).create("adventure", 3)
        return render_template("index.html", themes=list(WORLDS), example=serialize(example))

    @app.post("/generate-quest")
    def generate():
        try:
            body = request.get_json(silent=True)
        except RecursionError:
            body = None
        if not isinstance(body, dict):
            return jsonify(error="Send a JSON object with theme and difficulty."), 400
        try:
            quest = generator.create(body.get("theme"), body.get("difficulty"))
        except InvalidQuest as exc:
            return jsonify(error=str(exc), fields=exc.errors), 400
        quest = narrate(quest, app.config["OLLAMA_MODEL"])
        with history_lock:
            recent.appendleft(quest)
        return jsonify(serialize(quest))

    @app.get("/last-quests")
    def last_quests():
        with history_lock:
            snapshot = list(recent)
        if request.args.get("details") == "1":
            return jsonify([serialize(q) for q in snapshot])
        return jsonify([q.description for q in snapshot])

    return app
