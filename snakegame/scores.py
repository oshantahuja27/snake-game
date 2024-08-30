import json
from datetime import date
from pathlib import Path

STORE = Path(__file__).resolve().parent.parent / "scores.json"
KEEP = 5


class Scores:
    def __init__(self, path=STORE):
        self.path = path
        try:
            self.data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.data = {}

    def top(self, level):
        return self.data.get(level, [])

    def best(self, level):
        rows = self.top(level)
        return rows[0]["score"] if rows else 0

    def add(self, level, score, speed):
        if score <= 0:
            return False
        beat = score > self.best(level)
        rows = self.top(level) + [{"score": score, "speed": speed, "day": date.today().isoformat()}]
        self.data[level] = sorted(rows, key=lambda row: -row["score"])[:KEEP]
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        return beat
