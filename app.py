"""Run locally with python app.py or import app from a WSGI server."""
import os

from startrail.web import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8000")))
