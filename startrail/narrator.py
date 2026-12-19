"""Optional local inference. The model adds atmosphere, never game rules."""
import json
from dataclasses import replace
from http.client import HTTPConnection, HTTPException


def narrate(quest, model):
    if not model:
        return quest
    prompt = (
        "You write compact fantasy quest briefs. Add one vivid sensory detail to this "
        "scene in a single English sentence of at most 16 words. No new goals, dialogue, "
        "headings, markup or explanations. Output only that sentence.\n" + quest.story
    )
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False,
                          "options": {"num_predict": 48, "temperature": 0.85}})
    # Only a fixed local endpoint receives the server's own story text.
    connection = HTTPConnection("127.0.0.1", 11434, timeout=6)
    try:
        connection.request("POST", "/api/generate", payload, {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            return quest
        data = json.loads(response.read(16384))
        line = data.get("response") if isinstance(data, dict) else None
        if not isinstance(line, str):
            return quest
        line = line.strip()
        if (not 12 <= len(line) <= 140 or not line.isprintable()
                or not line.endswith(".") or any(c in line[:-1] for c in "<>#*.!?")):
            return quest
        return replace(quest, story=f"{quest.story} {line}", source="ollama")
    except (OSError, HTTPException, ValueError, RecursionError):
        return quest
    finally:
        connection.close()
