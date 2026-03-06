# Energy Grid Simulation & RAG Agents

Hey there! This is a little project I've been working on to simulate an energy grid that uses AI agents and RAG (Retrieval-Augmented Generation). 

## What's this about?
Basically, it runs a 24-hour simulation of an energy grid. There's a dashboard (built with Dash) to visualize what's happening, and an AI advisor throwing in some smart insights using Groq and a vector database. 

It handles things like:
- Different types of power generators (solar, wind, thermal, etc.)
- Varying load profiles throughout the day
- Unexpected events (like a sudden drop in wind power)
- A RAG stack that actually explains *why* the grid is doing what it's doing

## How to run it
Make sure you've got the stuff in `requirements.txt` installed, then just run:

```bash
python main.py
```

This runs the simulation first to give you a quick text summary, and then spins up the local dashboard at `http://127.0.0.1:8050`.

## Tech Stack
- Python (multiprocessing, pandas, etc.)
- Dash/Plotly for the UI
- Langchain / Groq for the LLM Advisor 
- XGBoost for some ML predictions under the hood

Feel free to poke around. The main simulation logic is in `simulation/` and the AI/RAG stuff is under `rag/`. 
