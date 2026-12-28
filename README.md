# The price of letting agents look around

A plan-bound monitor blocks every agent action that is not in the plan. That also blocks harmless lookups. This project measures how much work comes back, and what can leak, when unplanned lookups are allowed.

**Paper:** [paper/price_of_looking.pdf](paper/price_of_looking.pdf)

![Main result](figures/fig1_tradeoff.png)

- **Blocking is expensive.** Agents finished 69% of harmless tasks, against 99% with no blocking.
- **Looking inside the user's own files is close to free.** File-only tasks went from 83% to 99%, with no extra leaks.
- **Plans leak through their blanks.** Every staged leak that got past strict blocking used a step the planner had left as "?".
- **A one-line flag helps the reviewer.** Listing the words that come from the user's files cut approved leaks from 14.5% to 0.2%.

Limits: 40 small invented tasks and simple staged leaks. The one live attack never worked, so this shows what each rule would stop and not how often attacks happen. The combined "guarded" rule was designed after seeing the results.

## What is here

- `paper/`: the paper and the script that builds it
- `PLAN.md`: hypotheses and analysis, written before any model call (not registered with an outside service)
- `CHANGES.md`: everything that changed after that, including eight missing runs
- `data/worlds.py`, `env.py`: the invented offices, tasks and simulated tools
- `cache/`: every model reply with its prompt and cost
- `results/`: parsed runs and analysis

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python replay.py
python why_leaks.py
python analyze.py
python figures.py
python paper/build.py
```

This uses the saved replies, so it needs no API keys. `replay.py` rebuilds the main results from them. `run.py` and `run_guarded.py` make new calls if a reply is missing.

## Disclosure

Claude, an AI model made by Anthropic, wrote the offices, tasks, code, analysis and first draft of the paper under the author's direction. Two of the four models tested are Claude models.
