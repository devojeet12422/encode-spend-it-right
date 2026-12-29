# Data source & honesty

- **Real public posts**: `mukhopadhyay/youtubers-saying-things` on GitHub,
  **CC0 1.0 Universal** licence (verified in repo LICENSE, 29 Dec 2026).
  2,515 YouTube videos from 91 channels, collected around Feb 2022.
- We kept 89 creators with ≥14 posts = **2,491 posts** in `real_posts.csv`.
  Creator names, titles, URLs and transcripts were **dropped**; creators are
  renamed Creator 01–89. No scraping by us, no creator contact.
- Views/subscribers are rounded public counts (e.g. "13M views"), so metrics
  are approximate. Release age in source is coarse ("4 years ago"), so the
  temporal split (oldest 70% train / newest 30% test per creator) is
  approximate. Older videos also had longer to accumulate views — a known
  limitation we disclose, not hide.
- **Simulated**: prices only. Demo rate card ₹100 CPM = ₹0.10 per predicted
  view, labelled everywhere. No real rate cards, no booking.
- **Not invented**: no engagement rate, fake-follower or brand-safety scores
  (dataset has none). Auditor veto uses derived real signals: view
  volatility (IQR of log views) and views-per-follower mismatch.
- LLM baseline: an LLM guessed views for 30 test posts from features only
  (`llm_sample_features.csv`); actuals were in a separate key file unseen at
  guess time (`llm_guesses.csv`, scored in `evaluate_real.py`).
