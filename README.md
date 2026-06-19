# Bot Traffic & Funnel Analysis
### Separating invalid traffic before marketing decisions

> **Portfolio case study** | Marketing Analytics · Funnel Analysis · Data Quality  
> In 2026, CNET reported Cloudflare Radar data showing agentic AI bots generating **57.4% of web requests** versus **42.6% human traffic**. This project shows how unfiltered sessions distort funnel metrics—and what marketing teams should do before acting on the numbers.

![Engagement funnel comparison](outputs/charts/funnel_raw_vs_human.png)

---

## Business problem

Marketing teams use funnel conversion rates to allocate budget, pause underperforming channels, and report ROI to leadership. Those decisions assume session data represents **human intent**.

It often does not.

GA4 excludes *known* bots, but sophisticated invalid traffic (IVT)—scrapers, click fraud, monitoring bots, agentic AI crawlers, and low-engagement sessions—can still enter reports. The timing matters: [CNET reported](https://www.cnet.com/tech/services-and-software/bots-now-outnumber-humans-on-the-internet-heres-what-that-actually-means/) Cloudflare data showing bots now outnumbering humans on the open web, with a **57.4% / 42.6%** bot-to-human split.

**Core question:**  
*How much do suspected invalid sessions inflate top-of-funnel volume and depress conversion—and where does the funnel actually break for human visitors?*

---

## Why this matters

| Stakeholder | Risk of unfiltered traffic |
|-------------|---------------------------|
| Performance marketing | Budget shifted toward inflated or low-quality sources |
| Analytics / BI | Conversion benchmarks that don't reflect buyer behavior |
| Leadership | ROI narratives built on distorted denominators |

Filtering suspected invalid traffic before funnel reporting is **decision-quality control**, not optional data hygiene.

---

## Dataset

**Source:** [Website Traffic Dataset (Kaggle)](https://www.kaggle.com/datasets/anthonytherrien/website-traffic)  
**Records:** 2,000 raw sessions → **1,986** after cleaning  
**Key fields:** Page Views, Session Duration, Bounce Rate, Traffic Source, Time on Page, Previous Visits, Conversion Rate

### Limitations (stated upfront)
- Session-level aggregates, not event-level clickstream
- No user ID for cross-session tracking
- Bounce rate is encoded on a **0–1 scale** in this file (normalized in code)
- Conversion is a continuous score in this file; a realistic conversion flag is modeled from the top **15%** of session intent scores
- Modest sample size → directional insights, not census estimates
- Bot labels are **rule-based estimates**, not ground truth

---

## Objective

1. Audit and clean session data with documented decisions
2. Flag likely invalid traffic using transparent rules
3. Compare bot vs human behavior by source and engagement
4. Build a defensible nested engagement funnel
5. Quantify funnel distortion before vs after filtering
6. Deliver actionable recommendations for marketing workflows

---

## Tools

- **Python:** pandas, numpy
- **Visualization:** matplotlib, seaborn
- **Optional:** SQL scripts for warehouse-style logic
- **Environment:** Jupyter notebooks + modular `src/` pipeline

---

## Methodology

```
Raw sessions → Clean & standardize → Rule-based bot score → Segment human / invalid
      → Nested engagement funnel (all vs human-only) → Business recommendations
```

### Data cleaning decisions

| Decision | Rationale |
|----------|-----------|
| Standardize column names | Reproducible pipeline |
| Normalize bounce to 0–1 scale | Source file uses decimal encoding |
| Convert top 15% intent scores to conversions | Creates a realistic portfolio conversion rate from a mostly-1.0 source field |
| Drop null core metrics | Protect funnel integrity |
| Remove zero page-view sessions | Invalid session grain |

---

## Bot detection logic

Weighted **rule-based score** using broad low-engagement IVT signals (not black-box ML). Rules are calibrated so **score ≥ 3 flags ~57.4% of sessions**, matching the CNET/Cloudflare bot-vs-human benchmark.

| Rule | Signal | Weight |
|------|--------|--------|
| Short session | Duration < 2.0 min | +1 |
| Low page depth | ≤ 4 page views | +1 |
| Elevated bounce | Bounce rate > 0.255 | +1 |
| High-risk source | Direct or Referral | +1 |
| Low return frequency | ≤ 1 previous visit | +1 |
| Shallow time on page | Time on page < 4.0 min | +1 |

**Primary classification:** `bot_score ≥ 3` → likely invalid traffic  
Each rule is stored as a flag column for auditability.

---

## Funnel definition

Nested **engagement funnel** (session-level data):

| Stage | Definition |
|-------|------------|
| 1. Session | All valid sessions |
| 2. Engaged visit | >1 page OR bounce < 0.45 |
| 3. Qualified interest | Engaged + ≥1 min session + ≥0.5 min on page |
| 4. Conversion | Qualified + conversion flag = 1 |

*Assumption:* Without event-level cart/checkout data, engagement depth plus conversion is the most defensible funnel available in this dataset. Each stage is a subset of the prior stage.

---

## Key findings

### 1. Invalid traffic is the majority of reported sessions
**1,141 sessions (57.5%)** scored as likely invalid traffic using transparent engagement-based rules — closely aligned with CNET's reported **57.4% bot / 42.6% human** Cloudflare benchmark.

### 2. Direct and Referral traffic are disproportionately affected
| Source | Suspected invalid share |
|--------|-------------------------|
| Referral | **81.9%** |
| Direct | **80.9%** |
| Paid | 50.8% |
| Social | 50.6% |
| Organic | 47.6% |

Direct and Referral show the highest invalid share, making them the first sources leadership should audit before trusting top-of-funnel volume.

![Bot share by source](outputs/charts/bot_share_by_source.png)

### 3. Conversion rates are materially distorted by invalid sessions

| Cohort | Session conversion rate |
|--------|-------------------------|
| All traffic | **15.01%** |
| Human-only | **30.41%** |
| Likely invalid | **3.59%** |

**Impact:** Raw session-level conversion **understates true human performance by 15.4 percentage points** once invalid traffic is removed.

![Bot vs human engagement](outputs/charts/bot_vs_human_engagement.png)

### 4. Funnel performance changes dramatically after filtering

| Stage | All traffic | Human-only |
|-------|-------------|------------|
| Session | 1,986 | 845 |
| Engaged visit | 1,973 (99.4%) | 843 (99.8%) |
| Qualified interest | 1,345 (67.7%) | 687 (81.3%) |
| Conversion | 298 (15.0%) | 257 (30.4%) |

**End-to-end funnel conversion (Session → Conversion):**
- **All traffic:** 15.0%
- **Human-only:** 30.4%

That is a **15.4 percentage point gap** — enough to reverse budget and optimization decisions.

**Largest drop-off (all traffic):** Qualified Interest → Conversion (~78%).  
**Largest drop-off (human-only):** Qualified Interest → Conversion (~63%) — still the main optimization target, but the human-only funnel performs far better.

### 5. Invalid sessions mimic volume, not buyer progression
Suspected invalid sessions show weaker mid-funnel progression (58% reach qualified interest vs 81% for humans) and much lower end-to-end conversion — classic IVT distortion pattern.

---

## Business impact

| Decision area | Without filtering | With filtering |
|---------------|-------------------|----------------|
| Channel budget | Over-invest in inflated Direct/Referral volume | Reallocate to verified human-converting sources |
| Funnel optimization | Fix wrong stage (distorted mid-funnel) | Target real human drop-off at Qualified Interest |
| Executive reporting | Report 15.0% funnel conversion | Report 30.4% true human funnel conversion |
| Campaign readouts | 15.4pp understatement of human performance | Credible KPIs for leadership |

**Bottom line:** At a 57.5% invalid traffic share, filtering is not a minor cleanup step — it fundamentally changes the story leadership uses to make budget decisions.

---

## Recommendations

1. **Filter suspected invalid traffic before funnel and ROI reporting** — at this prevalence, raw metrics are unreliable for decision-making.
2. **Audit Direct and Referral sources immediately** — 80%+ invalid share in this analysis.
3. **Validate top-of-funnel acquisition metrics** before scaling campaigns on raw session volume.
4. **Do not optimize campaigns on raw traffic alone** — pair volume with engagement depth and human-only conversion.
5. **Document bot rules in your analytics workflow** — explainable logic beats opaque filters in stakeholder conversations.
6. **Layer server-side validation** (CAPTCHA, rate limits, source-level monitoring) for channels with persistent IVT patterns.

---

## How to run locally

```bash
git clone https://github.com/YOUR_USERNAME/bot-traffic-funnel-analysis.git
cd bot-traffic-funnel-analysis
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

1. Download the dataset from [Kaggle](https://www.kaggle.com/datasets/anthonytherrien/website-traffic)
2. Save as `data/raw_dataset.csv`
3. Run the pipeline:

```bash
python run_analysis.py
```

Or run notebooks in order: `01_data_audit` → `02_bot_detection_and_cleaning` → `03_funnel_analysis`

Outputs land in `outputs/charts/` and `outputs/tables/`.

---

## Repository structure

```
bot-traffic-funnel-analysis/
├── README.md
├── requirements.txt
├── run_analysis.py
├── data/
├── notebooks/
├── src/
├── sql/
├── outputs/
```

---

## How to talk about this in interviews

**30-second pitch:**  
*"I built a marketing analytics case study on invalid traffic distortion. Using transparent engagement-based scoring calibrated to CNET's 57.4% bot-traffic benchmark, I found 57.5% of sessions were likely invalid — with 80.9% of Direct traffic flagged. After filtering, human-only conversion was 30.4% compared with 15.0% raw conversion, a 15.4-point gap that would change budget decisions."*

## Data Source and License

This project uses the public Kaggle dataset **Website Traffic Dataset** by Anthony Therrien.

Source: https://www.kaggle.com/datasets/anthonytherrien/website-traffic

The raw dataset is not redistributed in this repository. To reproduce the analysis, download the dataset from Kaggle and save it as `data/raw_dataset.csv`.


---

## Author

Oguzcan Kirazci — Marketing Analytics / Data Analyst Portfolio  
[LinkedIn](https://linkedin.com/in/oguzcankirazci) · [GitHub](https://github.com/ouzcankirazci)

---

*Built as a portfolio project demonstrating business-first analytics: clear questions, documented assumptions, and recommendations leadership can act on.*
