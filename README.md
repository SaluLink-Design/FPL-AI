## AI FPL Suggestion Generator (CLI)

### Setup

1) Create and activate a virtual environment (optional but recommended).
2) Install dependencies:

```bash
pip install -r requirements.txt
```

### Usage (CLI)

```bash
python predict.py
```

The command fetches live FPL data (cached in `data_cache/` for 6 hours), scores players using a weighted model, assembles a valid 15-player squad under budget and team limits, and prints:
- Best XI grouped by position
- Bench
- Captain and vice-captain tags
- Simple transfer suggestions (top in/out)

### Weights
Default weights are defined in `fpl_ai/scoring.py`:
- form: 40%
- predicted_points (blend of form and PPG): 30%
- fixture difficulty: 20%
- value per million: 10%

You can tweak these in code or expose args later.

### Optional UI
You can add a Streamlit UI with a single Predict button and a table view. Example starting point:

```bash
pip install streamlit
```

Create `app.py` and display the same outputs in a table.

### Notes
- Data sources:
  - `https://fantasy.premierleague.com/api/bootstrap-static/`
  - `https://fantasy.premierleague.com/api/fixtures/`
- Caching is stored in `data_cache/` and expires after 6 hours by default.


