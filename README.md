# Energy Grid Simulation with AI Agents & RAG

A sophisticated energy grid simulator featuring autonomous agents and Retrieval-Augmented Generation (RAG) to provide real-time, knowledge-grounded explanations of grid operations.

## 🎯 Project Overview

This project demonstrates how AI agents can intelligently manage an energy grid while leveraging domain-specific knowledge from historical documents and regulatory standards. The system combines:

- **Grid Simulation**: 24-hour realistic energy grid with multiple generator types
- **Autonomous Agents**: Grid operators and renewable aggregators that make real-time decisions
- **RAG System**: Contextual explanations grounded in ENTSO-E standards and grid codes
- **Interactive Dashboard**: Live visualization of grid state and AI explanations

## 🏗️ Architecture

### Components

```
Energy Grid Simulation
├── Simulation Engine (simulation/)
│   ├── grid.py          - Main grid simulation loop
│   ├── agents.py        - Grid operator and renewable aggregator agents
│   ├── generators.py    - Wind, solar, thermal, hydro generator models
│   └── metrics.py       - Grid state computation
├── RAG System (rag/)
│   ├── advisor.py       - LLM-powered advisor with caching
│   ├── retriever.py     - Vector DB retrieval (ChromaDB)
│   ├── ingest.py        - Document ingestion pipeline
│   └── db/              - Persistent vector embeddings
├── Dashboard (dashboard/)
│   └── app.py           - Dash web interface
└── Data (data/)
    ├── load_profile.csv - Regional load patterns
    └── pdfs/            - Grid operation standards
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip or conda

### Installation

1. Clone/download this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
export ANTHROPIC_API_KEY='your-key-here'
```

### Running the Simulation

**Full Day Simulation + Dashboard:**
```bash
python main.py
```

This will:
1. Run a 24-hour grid simulation (288 steps × 5 minutes)
2. Generate AI explanations for critical events
3. Launch a web dashboard at `http://127.0.0.1:8050`

**Quick Test:**
```bash
python -c "
from simulation.grid import GridSimulation
sim = GridSimulation()
sim.run(steps=24)  # 2 hours
sim.summary()
"
```

## 📊 Dashboard Features

The interactive dashboard displays:

- **Grid Advisor Panel**: Latest grid event with AI explanation
- **Supply vs Demand**: Real-time generation vs. load
- **Generation Mix**: Stacked area chart of renewable and thermal
- **Grid Stability**: Frequency tracking (target 50 Hz)
- **Renewable Share**: Percentage of clean energy
- **Action Log**: Complete record of agent actions with explanations

## 🤖 How It Works

### Simulation Loop

1. **Generator Step**: Each generator updates output based on time of day
   - Solar: peaks at noon
   - Wind: variable with ~50% capacity factor
   - Thermal: controllable, ramping constraints
   - Hydro: fast-response, energy-limited

2. **Load Profile**: Regional demand varies by hour (CSV-based)

3. **Grid State Computation**:
   - Total generation vs. total load
   - Frequency calculation (simplified physics model)
   - Renewable share percentage

4. **Agent Decision Making**:
   - **Grid Operator**: Activates thermal/hydro for supply shortfalls
   - **Renewable Aggregator**: Curtails excess renewables

5. **RAG Advisor**: Explains significant actions using:
   - Vector retrieval from ENTSO-E standards
   - Claude LLM for natural language synthesis
   - Caching to avoid duplicate LLM calls

### RAG System

The advisor uses a two-stage process:

**Stage 1: Retrieval**
- Query: "frequency deviation hydro response" (for example)
- Vector search against embedded grid standards
- Returns 3 most relevant document chunks

**Stage 2: Generation**
- Claude synthesizes explanation using:
  - Current grid state (frequency, mismatch)
  - Agent action that was taken
  - Retrieved regulatory context
  - German technical terminology

Example output:
```
"The GridOperator increased Hydro output by 30 MW to restore grid frequency 
after it dropped below 49.95 Hz. Per ENTSO-E Article 3.1, Primärregelleistung 
must activate within 30 seconds when frequency deviates. Without this response, 
frequency would continue falling toward the 49.2 Hz protection limit."
```

## 📁 File Structure

### Key Files

- `main.py` - Entry point (simulation + dashboard)
- `requirements.txt` - Python dependencies
- `simulation/generators.py` - Generator models (wind, solar, thermal, hydro)
- `simulation/agents.py` - Grid operator and renewable aggregator logic
- `simulation/grid.py` - Main simulation loop and GridSimulation class
- `rag/advisor.py` - LLM advisor with caching
- `rag/retriever.py` - Vector DB retrieval with singleton pattern
- `rag/ingest.py` - Document ingestion (handles missing PDFs gracefully)
- `dashboard/app.py` - Dash application

### Data Files

- `data/load_profile.csv` - Hourly demand patterns (0-23 hours)
- `data/pdfs/` - Grid standard documents (optional)
- `rag/db/` - ChromaDB persistent storage

## ⚙️ Configuration

### Generator Capacity (simulation/grid.py)

Modify `build_grid()` to change:
- Generator capacity (MW)
- Number of generators
- Cost per MWh
- Target output levels

### Thresholds (simulation/agents.py)

- `RESERVE_THRESHOLD_HZ`: When to activate hydro (default: 49.95 Hz)
- `EMERGENCY_THRESHOLD_HZ`: Load shedding trigger (default: 49.2 Hz)
- `RESERVE_DEADBAND_MW`: Minimum mismatch to trigger actions (default: -5 MW)

### RAG Parameters (rag/advisor.py)

- `n_results`: Number of document chunks to retrieve (default: 3)
- `max_tokens`: LLM response length (default: 300)
- Cache behavior: Explanation caching reduces API calls

## 🔧 Development Notes

### Performance Optimization

The retriever uses a singleton pattern to avoid reloading the embedding model:
```python
_model = None  # Global cache
def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model
```

Advisor caches explanations by action type to reduce LLM calls during repeated actions.

### Error Handling

- Missing PDFs: Falls back to synthetic training data
- Missing API Key: Generates plausible explanations based on domain rules
- Network errors: Simulation continues, log entries are recorded

### Testing

```bash
# Test imports
python -c "from simulation.grid import GridSimulation; print('OK')"

# Test RAG retrieval
python -c "from rag.retriever import retrieve; print(len(retrieve('frequency')))"

# Test ingestion
python rag/ingest.py
```

## 📚 Domain Context

This simulator is based on German/European grid standards:

- **ENTSO-E**: Network Code for Requirements for Grid Connection
- **BNA**: Bundesnetzagentur Monitoring Reports
- **TenneT**: German TSO grid code

Key concepts:
- Frequency target: 50 Hz ±0.2 Hz (normal operation)
- Primärregelleistung (Primary Reserve): Activated when f ≠ 50 Hz
- Einspeisemanagement (Feed-in Management): Renewable curtailment
- Lastabwurf (Load Shedding): Emergency frequency support

## 🤝 Contributing

To extend this project:

1. **New Generator Types**: Add class to `generators.py`, update `build_grid()`
2. **New Agents**: Inherit from agent pattern, implement `evaluate()` method
3. **Grid Metrics**: Extend `GridState` class and `compute_derived()`
4. **Dashboard Widgets**: Add to `dashboard/app.py` using Dash components

## 📝 License

This project is for educational and research purposes.

## 🎓 Learning Outcomes

This project demonstrates:

- **Multi-agent systems**: Coordinated decision-making
- **Retrieval-Augmented Generation**: Grounding AI outputs in domain knowledge
- **Real-time visualization**: Live dashboard with WebSocket-like updates
- **Energy systems modeling**: Physics-based grid simulation
- **LLM integration**: API usage, error handling, optimization

## ❓ Troubleshooting

**Dashboard won't launch:**
- Check port 8050 is available: `lsof -i :8050` (Linux/Mac)
- Try different port in `main.py`: `app.run(port=8051)`

**Slow simulation:**
- LLM calls are the bottleneck; reduce advisor frequency
- RAG retrieval caches models; first run is slower
- Run without advisor: comment out `self.advisor` initialization

**Missing PDFs:**
- Simulator gracefully handles missing documents
- Fallback synthetic text is used from `ingest.py`
- PDFs are optional for functionality

**API Key Issues:**
- Check `echo $ANTHROPIC_API_KEY`
- Advisor falls back to rule-based explanations if key is missing
- Simulation runs normally without LLM

## 📞 Support

For issues or questions:
1. Check error messages in the console output
2. Review the code comments in relevant files
3. Examine the dashboard for hints from live data

---

**Built with Python, Claude AI, ChromaDB, and Dash**
