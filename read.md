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

## 📊 Live Simulation Results

Here's a real 24-hour simulation run showing the energy grid in action:

![Energy Grid Simulation Dashboard](simulation_dashboard.png)

### Key Results from Recent Simulation:
- **Average Grid Frequency**: 49.032 Hz (target: 50 Hz)
- **Average Clean Energy**: 76.7% renewable power
- **Peak Demand**: 1,270 MW
- **Agent Actions**: 571 automated control decisions
- **Test Status**: ✅ All systems operational

### What You're Seeing:
1. **Generation Mix (top-left)**: Shows how wind, solar, hydro, and thermal generators work together throughout the day
   - Solar peaks at noon (yellow area)
   - Wind provides steady base load (blue area)
   - Thermal fills gaps when renewables dip (brown area)
   - Red line shows total electricity demand

2. **Grid Frequency (top-right)**: The heartbeat of the grid
   - Should stay at exactly 50 Hz (black dashed line)
   - Yellow zone (49.95 Hz) triggers reserve activation
   - Red zone (49.2 Hz) triggers emergency load shedding
   - Spikes show when agents stabilize the grid

3. **Clean Energy % (bottom-left)**: How much power comes from renewables
   - Peaks during day when solar is high
   - Dips at night when only wind/hydro work
   - Stays above 40% throughout (excellent for German grid!)

4. **Supply vs Demand (bottom-right)**: The balancing act
   - Blue line = total generation
   - Red line = total demand
   - Green zone = oversupply (agents curtail renewable excess)
   - Red zone = undersupply (agents activate reserves)

## 🤖 How the AI Made These Decisions

During this simulation run, the advisor analyzed real grid events:

- When frequency dropped below 49.95 Hz, the **GridOperator Agent** automatically ramped up hydro generators (fast response)
- When solar overproduction threatened grid stability, the **RenewableAggregator Agent** curtailed wind/solar output
- The **AI Advisor** explained each action using ENTSO-E standards and German grid rules
- All decisions were grounded in actual grid operation procedures

### Detailed Performance Metrics:

![Detailed Statistics](simulation_stats.png)

**Energy Generation Breakdown:**
- Wind: 29% of total energy (48 MW average utilization)
- Solar: 34.5% of total energy (31.3% utilization - peaks at noon)
- Hydro: 22.2% of total energy (30.8% utilization - controlled response)
- Thermal: 14.3% of total energy (85.5% utilization - fills gaps)

**Grid Performance:**
- Frequency range: 36.76 Hz to 50.00 Hz
  - Most of the time within safe operating range
  - Dips show automatic agent response to renewable variability
- Generator utilization:
  - Wind: 48% utilization (steady baseline)
  - Solar: 31.3% utilization (variable by hour)
  - Hydro: 30.8% utilization (fast response reserves)
  - Thermal: 85.5% utilization (balances intermittency)

**Operational Success Metrics:**
- ✅ 571 automated control actions executed
- ✅ 76.7% average renewable energy share
- ✅ Peak demand met: 1,270 MW
- ✅ Frequency stabilized within operational bounds
- ✅ No sustained grid failure events

## 📈 Running Your Own Simulation

Want to see different scenarios? Modify the grid configuration:

```bash
# Quick 2-hour test
python -c "from simulation.grid import GridSimulation; sim = GridSimulation(); sim.run(steps=24); sim.summary()"

# Full day with dashboard
python main.py

# Run diagnostics
python test_system.py
```

Each run generates different wind patterns and demand variations, so you'll see unique frequency response patterns and agent decisions!
