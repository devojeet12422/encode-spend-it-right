# Spend It Right — EnCode 2027 (IIT Guwahati × Live2.ai) Round 1

AI-native creator campaign planner. A brand manager states a goal in plain
words (English / Hindi / Hinglish) with a budget (brief example: ₹10,00,000);
three agents produce a spending plan the manager can question, change and
approve.

## Run it

No build step, works offline. Open `index.html` in any browser, or:

```bash
cd ~/workspace/projects/encode-spend-it-right
python3 -m http.server 8000   # then open http://localhost:8000
```

## How it maps to the problem statement

| Brief requirement | Where it lives |
|---|---|
| Goal from a sentence, no forms/filters | Brief box + Hinglish parser (budget in lakh/₹, category, language, goal, risk-aversion) |
| Three agents | **Trend Scout** (topic momentum), **Influencer Intel** (trained performance model), **Campaign Auditor** (fake-follower / brand-safety veto) — visible in the agent log panel, including a settled disagreement |
| Trained model, predictions drive the plan | Ridge regression trained in-browser on post history; changing predictions changes ranking/allocation |
| Recommend who, how much, expected result | Funded plan table, per-creator spend, expected views as a low–high range, engagements |
| Why / what was given up / what could prove it wrong | "Why this plan" line + Risks & alternatives panel |
| Manager pushback | Budget slider + "Cut the budget to ₹6,00,000" chip re-plans; "Why not this creator?" explains rank/veto |
| Human-in-the-loop | Approval checkpoint with risk acknowledgement before "Approve plan"; export JSON / print-PDF |
| Guardrails | Auditor veto (fake-risk > 42% or safety < 62%), hard budget cap, 8% contingency reserve, 20% per-creator cap |

## Model & honest evaluation

- Features: log followers, engagement rate, topic trend, tutorial format,
  fake-follower risk, post recency. Target: log₁₀ views.
- **Temporal split**: older posts (first 10 per creator) train, newer posts
  (last 4) test — only pre-post information is used.
- Baselines shown in-app: creator's own recent average (MAE comparison).
  The brief's second baseline (an LLM guessing) still needs to be run and
  reported in the PDF — do not claim it until measured.
- Confidence: 80% prediction range from test residuals; in-app coverage is
  reported on the newer posts.
- Plan test (brief check #4), run 29 Dec 2026 on synthetic demo data
  (`evaluate_plan.py`, ₹10 lakh budget, scored on later posts):
  funded plan 14 creators / ₹7,86,000 / 11.76M actual views vs
  most-followed 8 creators / ₹9,10,500 / 13.24M views. Views/rupee
  14.97 vs 14.54 — funded plan slightly more efficient, fewer total
  views. Both numbers reported; rerun on real data before claiming.
- Demo metrics (`train_model.py demo_posts.csv`): 480 train / 192 test
  posts, model MAE 0.086 vs recent-average baseline 0.117 (log₁₀ views),
  80% range half-width 0.146, coverage 80%.

## ⚠️ Demo data honesty (read before submitting)

The brief says: *"Train and test your prediction model on real posts with
real results… Influencer Intel must use a model your team trained on real
posts… prompting alone does not [count]."* and *"hide creators' names."*

This prototype ships with a **clearly labelled synthetic demo dataset**
(48 anonymised simulated creators, simulated prices) so the full experience
works offline. **That alone will not satisfy the judges.** Before submitting:

1. Collect public post data you are allowed to use (public accounts only,
   names hidden, do not contact creators). Note the source in the PDF.
2. Put it in `posts.csv` with columns:
   `creator,followers,engagement_rate,trend,tutorial,fake_risk,post_index,views`
3. Run `python3 train_model.py posts.csv` — it trains the same ridge model
   with a temporal split and prints MAE vs baseline + 80% coverage.
4. Swap the demo generator in `index.html` for the real (anonymised) data,
   or load the trained weights. Keep simulated prices labelled as simulated.
5. Report failures honestly in the PDF, including where the model loses to
   baselines.

## Files

- `index.html` — the whole app (HTML/CSS/JS, no dependencies)
- `train_model.py` — stdlib-only training/evaluation pipeline for real data
- `README.md` — this file

## Submission checklist (deadline 6 Jan 2027, 11:59 PM IST)

Round 1 submission is a single ZIP containing:

- [x] GitHub repository link: https://github.com/devojeet12422/encode-spend-it-right
- [x] PDF report draft (4 pages): `encode-round1-proposal.pdf`
      (regenerate with `python3 make_pdf.py`; update metrics on real data)
- [ ] Live prototype link: https://devojeet12422.github.io/encode-spend-it-right/
      (enable GitHub Pages on repo main branch, verify signed-out)
- [ ] 2-minute demo video: one manager, unclear goal → confident decision
      (suggested script: type Hinglish brief → agents log → disagreement
      veto → "why not Creator 07?" → cut budget to ₹6 lakh → approve → export)
- [ ] Team size: Unstop shows 1–4 but organisers wrote 2–4 — add at least
      one teammate to be safe
- [ ] Real-data model swap + honest metrics (see above) — biggest scoring
      risk if skipped (Prediction & reasoning = 40%)
