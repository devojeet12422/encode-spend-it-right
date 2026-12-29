# Spend It Right — EnCode 2027 (IIT Guwahati × Live2.ai) Round 1

AI-native creator campaign planner. A brand manager states a goal in plain
words (English / Hindi / Hinglish) with a budget (₹10,00,000); three agents
produce a spending plan the manager can question, change and approve.

**Live**: https://devojeet12422.github.io/encode-spend-it-right/
**Repo**: https://github.com/devojeet12422/encode-spend-it-right

## Real data (not synthetic)

Trained on **2,491 real public YouTube posts, 89 anonymised creators**
(CC0 dataset `mukhopadhyay/youtubers-saying-things`; names/titles dropped).
See `DATA_SOURCE.md` for licence, limits and what is simulated (prices only,
₹100 CPM demo rate card, labelled everywhere).

## Honest evaluation (temporal split, older train / newer test)

- Train 1629 posts, test 773 posts (per creator 70/30)
- Ridge model MAE (log10 views): **0.134**
- Creator recent-average baseline MAE: **0.133** (model alone
  does NOT beat it — reported honestly)
- Final predictor = blend of ridge + recent average: **0.131**
- LLM-guessing baseline (30 test posts, features only): **0.157**
  (blend on same sample 0.153, recent 0.161)
- 80% prediction range: half-width 0.199 log10, test coverage 81%
- Worst creators: Creator 64 MAE 0.572, Creator 74 MAE 0.512, Creator 16 MAE 0.354
- Plan test ₹10 lakh, scored on real later posts, simulated prices:
  funded 8 creators / ₹894,500 / 10,071,994 actual views
  (11.26 views/₹) vs most-followed 6 /
  ₹910,500 / 10,619,775 (11.66 views/₹).
  **Funded plan loses slightly on efficiency** — category fit and volatility
  veto cost views; we report both numbers.

## Agents

Trend Scout (newer vs older median trend ratio), Influencer Intel (ridge +
recent-average blend, 80% range), Campaign Auditor (veto on extreme view
volatility / views-per-follower mismatch, 12 creators flagged).
Guardrails: hard budget cap, 8% contingency, 20% per-creator cap, human
approval checkpoint, export JSON.

## Reproduce

```bash
python3 train_real.py      # metrics.json, creators_real.json, LLM sample
python3 evaluate_real.py   # evaluation.json (plan test + LLM baseline)
python3 make_pdf.py        # encode-round1-proposal.pdf
python3 -m http.server 8000
```

Old synthetic demo files (`demo_posts.csv`, `generate_demo_data.py`,
`evaluate_plan.py`, `train_model.py`) kept for reference only — **not** used
in the live app or metrics above.

## Submission checklist (deadline 6 Jan 2027, 11:59 PM IST) — NOT submitted

- [x] Real-data model + honest metrics + LLM baseline
- [x] Live prototype, PDF report, ZIP ready
- [ ] 2-minute demo video (script in `VIDEO_SCRIPT.md`, record + add)
- [ ] Final submit only after user review
