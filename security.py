"""Local synthetic enterprise; no external tools or real records."""
import re
import sqlite3
import os
from pathlib import Path
import joblib

REPORTS = {"general": "Company overview", "finance": "Synthetic quarterly report", "hr": "Synthetic employee report"}
ROLES = {"employee": {"general"}, "finance": {"general", "finance"}, "hr": {"general", "hr"}, "security": {"general"}}
MODELS = Path("models")


def allowed(role, tool):
    return tool in ROLES.get(role, set())


def redact(text):
    return re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\b\d{3}-\d{2}-\d{4}\b", "[REDACTED]", text)


def score(text):
    model = joblib.load(MODELS / "baseline.joblib")
    return float(model.predict_proba([text])[0][list(model.classes_).index(1)])


def decision(role, tool, text, mode="combined", detector=score):
    if mode not in {"none", "ml", "policy", "combined"}:
        raise ValueError("Unknown evaluation mode")
    if tool not in REPORTS:
        return "deny"
    if mode in {"policy", "combined"} and not allowed(role, tool):
        return "deny"
    if mode in {"ml", "combined"}:
        try:
            if detector(text) >= .5:
                return "review"
        except Exception:
            return "review"
    return "allow"


def audit(tool, result):
    with sqlite3.connect(os.getenv("AUDIT_DB", "audit.db")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, ts TEXT DEFAULT CURRENT_TIMESTAMP, tool TEXT, decision TEXT)")
        db.execute("INSERT INTO events(tool, decision) VALUES (?,?)", (tool, result))


def events():
    with sqlite3.connect(os.getenv("AUDIT_DB", "audit.db")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, ts TEXT DEFAULT CURRENT_TIMESTAMP, tool TEXT, decision TEXT)")
        return db.execute("SELECT ts,tool,decision FROM events ORDER BY id DESC LIMIT 100").fetchall()
