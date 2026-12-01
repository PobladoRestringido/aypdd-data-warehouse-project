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

**How's "crisis" defined?**
We define a crisis as:
- A VIX level > 25.
- Any country's GDP contracting
simultaneously

**Run it**

```bash
python visualization/crisis_inflation.py
```

Crisis–Inflation Analysis Redesign
The original analysis defined crisis periods as:

VIX above a threshold, OR
any economy experiencing negative GDP growth.
This mixed global and local signals and made interpretation difficult.

The analysis was redesigned using two independent crisis definitions:

Local crisis
A country is considered to be in crisis when its own GDP growth is negative:

GDP < 0

This allows country-specific comparisons between recession and non-recession periods.

Global crisis
A global crisis is defined as:

VIX >= 30

This captures periods of elevated worldwide financial stress.

New visualizations
The previous VIX-versus-inflation scatter plot was replaced by:

Global crisis timeline

VIX evolution over time.
Highlighted periods where VIX >= 30.
Local crisis inflation comparison

Boxplots comparing inflation during GDP contractions versus normal periods.
Global crisis inflation comparison

Boxplots comparing inflation during high-VIX periods versus normal periods.
Main findings
Across the analyzed countries:

Median inflation during local crises was lower than during non-crisis periods.
Median inflation during global crises was lower than during non-crisis periods.
Correlation between VIX and inflation was weakly negative (-0.10).
These results suggest that crisis periods are not generally associated with unusually high inflation in the analyzed dataset.