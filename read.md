# Energy Grid Simulation & AI Agents

Hey there! This is a project I put together to simulate a 24-hour cycle of an energy grid. I didn't want it to just be a boring chart, so I added AI agents to the mix using something called RAG.

## What's RAG actually doing here?
RAG stands for **Retrieval-Augmented Generation**. Honestly, it's just a fancy way of saying "giving an AI an open book before asking it a test question." 

Instead of relying on whatever general, outdated info the AI was originally trained on, RAG lets the AI look up *specific* context from my own documents right before it answers. 

In this project, when something weird happens on the grid—like a sudden drop in wind power or a massive spike in energy demand—the AI first searches through a vector database (basically a super-smart search engine for text) to find similar historical events or operational rules. *Then* it uses that specific info to generate a much smarter, more accurate explanation. 

## So, what are the Agents?
The "agents" are just different AI roles or independent pieces of code that handle very specific jobs. Rather than having one massive script do everything, I split the work up:

- **Simulation Agents:** These automatically simulate how the grid components react. For example, if energy demand spikes in the evening, these agents automatically decide to fire up the thermal generators or drain the battery storage to keep the math balanced.
- **The LLM RAG Advisor Agent:** This is the observer. While the simulation runs, this agent watches for big shifts in the grid's frequency or energy shortages. When it spots an anomaly, it uses the RAG system to dig up relevant info, analyzes the current situation, and spits out a human-readable explanation of *why* the grid is acting that way and what it means. 

## How to run the whole thing
Just make sure you've installed everything in `requirements.txt`, then run:

```bash
python main.py
```

It'll run a full day's simulation, give you a quick text summary of what happened, and then pop open a live web dashboard at `http://127.0.0.1:8050` so you can visually see the energy mix and the AI advisor's real-time thoughts.

## What's under the hood?
- **Python** handling the heavy lifting and multiprocessing
- **Dash / Plotly** for the web dashboard and real-time charts
- **Langchain & Groq** powering the AI advisor and all the LLM thinking
- **ChromaDB / Vector DBs** for the RAG document lookup system
- **XGBoost** for some local machine learning predictions

Feel free to break things and experiment! The actual grid logic is inside the `simulation/` folder, and all the AI magic with the RAG agent is clustered in the `rag/` folder.
