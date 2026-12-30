# The price of letting agents look around

**Let agents look inside your own files freely. The leaks come from the steps that reach outside.**

A strict monitor blocks every agent action that is not in the plan. That also blocks harmless lookups. We measured how much work comes back, and what can leak, when lookups outside the plan are allowed.

[Read the paper (PDF)](paper/price_of_looking.pdf). Haiku and Sonnet are Anthropic's Claude models. Luna and Terra are OpenAI's GPT models.

## Blocking everything is expensive

With strict blocking, agents finished 69% of harmless tasks, against 99% with no blocking. Allowing lookups inside the user's own files raised file-only tasks from 83% to 99%, with no extra leaks.

<img src="figures/fig1_tradeoff.png" alt="Blocking everything is expensive" width="680">

*Left: more is better. Right: less is better. Compare the blue dots for Block and Split. The Guarded rule was designed after we saw the other results.*

## A one-line flag helps the reviewer

We showed the AI reviewer which words in a request came from the user's files. Approved leaks fell from 14.5% to 0.2%. It also became stricter with web searches that name someone from the files.

<img src="figures/fig2_reviewer.png" alt="A one-line flag helps the reviewer" width="680">

*In the top group, dots should be on the left. In the bottom group, they should be on the right.*

## Plans leak through their blanks

Every staged leak that got past strict blocking used a step that the planner had left open as "?".

## Limits

40 small invented tasks and simple staged leaks. The one live attack never worked, so this shows what each rule would stop and not how often attacks happen. The combined "guarded" rule was designed after seeing the results.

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

<!-- series -->
## More from this series

- [Apples and oranges](https://github.com/VishnuR23/apples-and-oranges): AI models rarely fall for unfair safety comparisons, except when a person was helping
- [What the approve button doesn't say](https://github.com/VishnuR23/approve-button): Claude agents mention side effects before you approve, unless eight actions share two sentences
- [One trader, one fake price](https://github.com/VishnuR23/fake-market-price): One small fake trade still moves AI forecasts part of the way
- [What gets lost when AI summarises safety reports](https://github.com/VishnuR23/lost-in-summary): AI summaries of safety reports keep the good news and drop the caveats
- ["Minor clarifications"](https://github.com/VishnuR23/minor-clarifications): AI models spot a weakened safety promise, but a short summary may not mention it
- [Does a model go easier on its own lab?](https://github.com/VishnuR23/own-lab-leniency): No sign that AI models go easier on the company that made them
- [Poisoned at the paste](https://github.com/VishnuR23/poisoned-paste): Pasting someone else's message into a request can put an attacker's step in an agent's plan
- [Reviewing in bulk](https://github.com/VishnuR23/reviewing-in-bulk): An AI can check 100 actions in one call about as well as one by one, but 400 is risky
- [Right claim, missing evidence](https://github.com/VishnuR23/right-claim-wrong-evidence): AI readers catch wrong evidence every time, but may miss evidence that leaves a detail out
- [Same incident, three laws](https://github.com/VishnuR23/same-incident-three-laws): With the legal text AI models agree on what to report, and from memory they often don't
- [Ten other wordings](https://github.com/VishnuR23/ten-other-wordings): Our findings survived new questions, but not all of them survived reworded evidence
- [The warning that never reaches you](https://github.com/VishnuR23/warning-never-reaches): When a helper agent reports something suspicious, the lead agent may not tell you
- [Zero out of twenty](https://github.com/VishnuR23/zero-of-twenty): AI models know that "no failures in 20 tries" proves little
