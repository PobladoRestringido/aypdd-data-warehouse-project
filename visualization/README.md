# visualization/

Charts and dashboards that turn the raw macro series in `fact_macro_observations.csv` into
answers to specific questions. Each file here is self-contained: it loads the CSV, derives
its own indicators, and saves a single image. Nothing in this folder feeds back into the
data pipeline — it's the last mile, read-only.

---

## `crisis_inflation.py` → `crisis_inflation.png`

**Question it answers:** *Do crisis periods often come with high inflation?*

**Short answer:** Not really. The chart shows a weak link (correlation ≈ +0.1) between
market stress and inflation, and that the largest inflation episodes in the sample happen
outside crisis windows.

**What it does**

- Reshapes the mixed-frequency CSV into a monthly panel: daily VIX → monthly average,
  monthly CPI → as-is, annual GDP → year-start snapshot.
- Flags a **crisis month** when the monthly-average VIX ≥ 25 *or* any economy is in a GDP
  contraction.
- Renders three linked panels in a dark neon theme:
  1. **Timeline** — VIX with US CPI overlaid and crisis periods shaded.
  2. **Scatter** — VIX vs. CPI across six economies, with a binned median trend.
  3. **Heatmap** — CPI by country and month, with a crisis rug along the top.
- Prints a median/mean inflation table for crisis vs. calm months to the console.

**Run it**

```bash
python visualization/crisis_inflation.py