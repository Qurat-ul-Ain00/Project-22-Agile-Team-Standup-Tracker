from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import json
import os
from datetime import datetime
from openai import OpenAI

app = FastAPI()

DATA_FILE = "data/updates.json"
os.makedirs("data", exist_ok=True)

if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)

class Standup(BaseModel):
    user: str
    yesterday: str
    today: str
    blockers: str
    sprint_id: str
    date: Optional[str] = None

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)

def get_updates():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_update(update: Standup):
    updates = get_updates()
    update.date = datetime.now().isoformat()
    updates.append(update.dict())
    with open(DATA_FILE, "w") as f:
        json.dump(updates, f, indent=4)

def ai_analyze(prompt: str):

    try:
        response = client.chat.completions.create(
            model="llama3",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating analysis: {str(e)}"

@app.post("/submit")
def submit_update(update: Standup):
    save_update(update)
    return {"message": "Update submitted successfully"}

@app.get("/updates/{sprint_id}")
def get_sprint_updates(sprint_id: str):
    updates = get_updates()
    return [u for u in updates if u["sprint_id"] == sprint_id]

@app.post("/summary/{sprint_id}")
def generate_summary(sprint_id: str):
    updates = get_sprint_updates(sprint_id)
    if not updates:
        return {"summary": "No updates found for this sprint."}
    
    text = "\n".join([f"User: {u['user']}\nYesterday: {u['yesterday']}\nToday: {u['today']}\nBlockers: {u['blockers']}" for u in updates])
    prompt = f"Summarize the following standup updates for the team:\n\n{text}"
    return {"summary": ai_analyze(prompt)}

@app.post("/blockers/{sprint_id}")
def detect_blockers(sprint_id: str):
    updates = get_sprint_updates(sprint_id)
    if not updates:
        return {"blockers": "No updates found."}
    
    text = "\n".join([f"User: {u['user']} reported blockers: {u['blockers']}" for u in updates if u['blockers'].strip()])
    if not text:
        return {"blockers": "No explicit blockers reported."}

    prompt = f"Identify and prioritize the blockers from these updates:\n\n{text}"
    return {"blockers": ai_analyze(prompt)}

@app.post("/progress/{sprint_id}")
def estimate_progress(sprint_id: str):
    updates = get_sprint_updates(sprint_id)
    if not updates:
        return {"progress": "No updates found."}

    text = "\n".join([f"User: {u['user']}\nYesterday: {u['yesterday']}\nToday: {u['today']}" for u in updates])
    prompt = f"Estimate the sprint progress based on these updates. Are we on track?:\n\n{text}"
    return {"progress": ai_analyze(prompt)}

@app.get("/export/{sprint_id}")
def export_updates(sprint_id: str):
    updates = get_sprint_updates(sprint_id)
    if not updates:
        raise HTTPException(status_code=404, detail="No updates found")
    
    report = f"# Sprint Updates: {sprint_id}\n\n"
    for u in updates:
        report += f"## {u['date']} - {u['user']}\n"
        report += f"**Yesterday:** {u['yesterday']}\n"
        report += f"**Today:** {u['today']}\n"
        report += f"**Blockers:** {u['blockers']}\n"
        report += "---\n"
    
    return {"report": report}