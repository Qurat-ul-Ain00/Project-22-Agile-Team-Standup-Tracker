# Agile Team Standup Tracker

## Project Goal
Support software teams with an AI-powered asynchronous standup system.

## Setup
1. Create a virtual environment:
   `python -m venv venv`
   `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
2. Install dependencies:
   `pip install -r requirements.txt`
3. Install [Ollama](https://ollama.com/) and pull a model (e.g., `ollama pull llama3`).

## Running the Application
1. Ensure Ollama is running (`ollama serve`).
1. Start the Backend:
   `uvicorn backend.main:app --reload`
2. Start the Frontend (in a new terminal):
   `streamlit run frontend/app.py`

## Features
- **Submit Update**: Team members submit daily updates (Yesterday, Today, Blockers).
- **Summary Agent**: AI summarizes all updates for the sprint.
- **Blocker Detector**: AI highlights blockers.
- **Sprint Progress**: AI estimates progress.
- **Export**: Download a Markdown report of the sprint.