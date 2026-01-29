# COT Concepts and Feature Engineering

This document explains the core concepts, market participants, and the feature engineering process used in the COT analysis pipeline.

## Positioning Statistics

`add_positioning_stats()` answers **two critical questions** for each participant group:

1. **How extreme is current positioning vs its own history?**
   → `zscore_net`
2. **Where does current positioning sit within its historical range?**
   → `pct_rank_net`

And it does this:

* **separately per market**
* **separately per participant group**
* using a **rolling historical window**

This avoids cross-market and cross-group contamination.

### `_zscore()` — measuring *distance from normal*

```python
def _zscore(s: pd.Series) -> pd.Series:
    mean = s.rolling(lookback, min_periods=min_periods).mean()
    std  = s.rolling(lookback, min_periods=min_periods).std(ddof=0)
    return (s - mean) / std
```

### What happens here

For a **single group’s net positioning series**:

* Take the **last `lookback` weeks** (e.g. 52)
* Compute:

  * rolling **average** net position
  * rolling **standard deviation**
* Compare **current net** to that historical average

### Interpretation of `zscore_net`

| z-score | Meaning (COT logic) |
| ------- | ------------------- |
| 0       | normal positioning  |
| +1      | high long exposure  |
| +2      | very crowded long   |
| -1      | high short exposure |
| -2      | very crowded short  |

### Why `min_periods = 26`

* Do **not** trust statistics with too little history
* Before 26 weeks → result is `NaN`
* Prevents fake extremes early in the dataset

---

### `_pct_rank()` — measuring *relative extremity*

```python
def _pct_rank(s: pd.Series) -> pd.Series:
    return s.rolling(lookback, min_periods=min_periods).apply(
        lambda w: pd.Series(w).rank(pct=True).iloc[-1],
        raw=False
    )
```
### What this does

For each week:

* Look at the last `lookback` values
* Rank the **current value** within that window
* Express rank as a **percentage between 0 and 1**

### Interpretation of `pct_rank_net`

| Percentile | Meaning                        |
| ---------- | ------------------------------ |
| 0.50       | middle of range                |
| 0.80       | higher than 80% of past values |
| 0.95       | extreme                        |
| 0.05       | extreme (opposite side)        |

This is **distribution-free**:

* Doesn’t care about skew
* Works well even if net positions aren’t “normal”

That’s why pros prefer percentile ranks for **crowding detection**.


### Apply per market & per group

```python
d["zscore_net"] = d.groupby(["market", "group"])["net"].transform(_zscore)
d["pct_rank_net"] = d.groupby(["market", "group"])["net"].transform(_pct_rank)
```

### Why `groupby(["market", "group"])`

This ensures:

* NASDAQ Leveraged Money is compared **only to itself**
* Dealers are not compared to Asset Managers
* Different markets don’t pollute each other

This is **critical** for correctness.


### Why it matters

Think of this function as building a **positioning dashboard**.

For each group, each week, you now know:

#### `zscore_net`

> “How stretched is this group compared to its own history?”

* Large positive → crowded long → upside risk
* Large negative → crowded short → squeeze risk

#### `pct_rank_net`

> “Is this among the most extreme positions we’ve seen recently?”

* > 0.90 → late-stage positioning
* < 0.10 → panic / capitulation zone

---

### Why both are used

| Metric     | Strength            | Weakness          |
| ---------- | ------------------- | ----------------- |
| z-score    | Intuitive magnitude | Sensitive to skew |
| percentile | Robust to skew      | Loses magnitude   |

Using **both**:

* gives stability
* reduces false signals
* improves regime classification


It only answers:

> **“Where are we in the positioning cycle?”**

---

### Simple mental model

Imagine a fuel gauge:

* `net` = how much fuel is in the tank
* `zscore_net` = how full compared to normal
* `pct_rank_net` = how full compared to the last year

This function tells you **how much fuel is left** — not when the engine stalls.

## Extreme Flags and Regimes

`add_extreme_flags()` converts **raw positioning numbers** into **interpretable risk states**:

* identifies **crowded positioning**
* classifies **positioning regimes** (build-up vs unwind vs covering)

It does **not** predict price — it labels **positioning behavior**.

---

### Explanation

#### 1) Extreme positioning flags (crowding)

```python
d["extreme_long"]  = d["pct_rank_net"] >= extreme_pct
d["extreme_short"] = d["pct_rank_net"] <= (1 - extreme_pct)
```

* Uses **rolling percentile rank** of net positioning
* `extreme_pct = 0.70` means:

  * `extreme_long` → top 30% most net-long observations
  * `extreme_short` → bottom 30% most net-short observations
* Purpose: identify **late-stage positioning risk**


#### 2) Net directional state

```python
d["net_direction"] = np.where(
    d["net"] > 0, "Net Long",
    np.where(d["net"] < 0, "Net Short", "Flat")
)
```

Classifies **current stance**, independent of momentum:

* `Net Long` → more longs than shorts
* `Net Short` → more shorts than longs
* `Flat` → balanced

---

#### 3) Positioning regime classification

```python
d["regime"] = np.select(
    [
        (d["net"] > 0) & (d["net_change"] > 0),
        (d["net"] > 0) & (d["net_change"] < 0),
        (d["net"] < 0) & (d["net_change"] < 0),
        (d["net"] < 0) & (d["net_change"] > 0),
    ],
    [
        "Long Build-Up",
        "Long Unwind",
        "Short Build-Up",
        "Short Covering",
    ],
    default="Neutral"
)
```

Defines **how positioning is evolving**:

* **Long Build-Up**
  Net long and increasing → bullish pressure building

* **Long Unwind**
  Net long but decreasing → exposure being reduced

* **Short Build-Up**
  Net short and increasing → bearish pressure building

* **Short Covering**
  Net short but decreasing → shorts buying back

* **Neutral**
  No clear directional change

---

### What this enables downstream

* Separates **direction** from **momentum**
* Flags **risk zones** (crowding)
* Feeds clean state labels into the **bias engine**
* Translates numbers into **behavioral market context**

This function turns positioning data into **actionable regimes**, not signals.

## Open Interest Features

`add_net_pct_oi_features()` measures **how strong and how unusual a group’s positioning is relative to total market participation**, not just in contracts, but **as a share of Open Interest**.

It adds:

* week-over-week change in conviction
* historical extremity of conviction

### Explanation

#### 1) Week-over-week change in net % of Open Interest

```python
d["net_pct_oi_change"] = d.groupby(["market", "group"])["net_pct_oi"].diff()
```

* Computes **weekly change** in net positioning **as a percentage of total OI**
* Interprets **flow**, not level

Meaning:

* Positive → group is increasing market share
* Negative → group is reducing exposure relative to total market

This answers:

> “Is this group gaining or losing influence this week?”

---

#### 2) Z-score of net %OI (historical extremity)

```python
d["zscore_net_pct_oi"] = (
    d.groupby(["market", "group"])["net_pct_oi"]
     .transform(lambda s: (s - s.rolling(lookback, min_periods=min_periods).mean())
                          / s.rolling(lookback, min_periods=min_periods).std(ddof=0))
)
```

* Uses a rolling window (e.g. 52 weeks)
* Standardizes current **net %OI** against its own history

Interpretation:

* `+2` → group controls unusually large share of OI
* `-2` → group unusually underexposed
* Near `0` → normal participation

This is **conviction-weighted positioning**, not raw size.

---

### Why this matters

* Raw `net` answers: *“How many contracts?”*
* `net_pct_oi` answers: *“How important is this group relative to the whole market?”*

Use cases:

* High `net` but low `net_pct_oi` → diluted signal
* Rising price + falling `net_pct_oi` → trend losing sponsorship
* Extreme `zscore_net_pct_oi` → dominance risk / reversal sensitivity

---

### How this differs from `zscore_net`

| Metric              | Measures                            |
| ------------------- | ----------------------------------- |
| `zscore_net`        | Absolute positioning vs history     |
| `zscore_net_pct_oi` | Market share / influence vs history |

Professionals use **both**:

* `net` for direction
* `%OI` for **conviction and sustainability**

---

### Downstream impact

This function:

* refines regime confidence
* improves bias scoring
* highlights **who actually controls the tape**

It turns positioning into **market influence**, not just exposure.


## Participant Groups Analysis

### Dealer (Dealer_Net)

#### Who they are

**Large banks and dealers**

* Primary dealers
* Swap dealers
* Market makers
* Structured product desks

#### In old COT terms: **“Commercials”**

But with an important nuance:

* They are **not directional traders**
* They are **inventory managers and hedgers**

#### What Dealer_Net really means

* Net long → dealers hedging client shorts
* Net short → dealers hedging client longs

⚠️ ** Dealer net are NOT to be interpreted as bullish or bearish**

#### How to use it

* As a **structural hedge flow**
* As a **mean-reversion anchor**
* As a signal of **where risk is being transferred**

---

### Asset Manager (AssetMgr_Net)

#### Who they are

**Institutional long-only money**

* Pension funds
* Mutual funds
* Sovereign wealth funds
* Insurance companies

#### In old COT terms **Commercial / Institutional investors**

But:

* They are **not hedging inventory**
* They are **allocating capital**

#### What AssetMgr_Net really means

* Net long → risk allocation ON
* Net short → risk reduction / defensive posture

#### How pros use it

* **Trend confirmation**
* **Regime filter** (risk-on vs risk-off)
* Slow, sticky positioning

Asset managers **do not flip fast**.

---

### Leveraged Money (LevMoney_Net)

#### Who they are

**Speculators**

* Hedge funds
* CTAs
* Macro funds
* Prop desks

#### In old COT terms **Non-Commercials / Speculators**

This is the **most important group for timing**.

#### What LevMoney_Net really means

* Net long → crowded long trade
* Net short → crowded short trade

#### How pros use it

* Sentiment
* Crowding
* Squeeze risk
* Reversal risk

If you want to track **one group only**, track **Leveraged Money**.

---

### Mapping table

| Your Column  | Who They Are       | Old COT Label         | Trading Use                 |
| ------------ | ------------------ | --------------------- | --------------------------- |
| Dealer_Net   | Banks / Dealers    | Commercials (hedgers) | Structural / mean-reversion |
| AssetMgr_Net | Pensions / Funds   | Institutional         | Regime / trend              |
| LevMoney_Net | Hedge funds / CTAs | Speculators           | Timing / crowding           |
| NonRept      | Retail             | Small traders         | Usually ignore              |

---

### How to actually trade with this (important)

#### Priority order

1️⃣ **LevMoney_Net_%OI** → timing & squeeze risk
2️⃣ **AssetMgr_Net_%OI** → trend validity
3️⃣ **Dealer_Net_%OI** → extremes & reversion zones

If all three align → **high-confidence environment**
If they diverge → **chop / fake moves**

---

### Final mental model

Think of it like this:

* **Dealers** → absorb and hedge risk
* **Asset Managers** → decide where capital lives
* **Leveraged Money** → pushes price until it breaks

Price turns when:

> **Leveraged Money is offsides and Dealers stop absorbing**

That’s the core COT edge.

## Terms

**OI** stands for Open Interest.
In trading terms, Open Interest (OI) is the total number of outstanding contracts (futures or options) that are currently open and not yet closed or settled.

### What OI actually tells

Think of OI as “how much capital is committed” to a market.

* **OI increases** → new money is entering (new positions being opened)
* **OI decreases** → positions are being closed (profit-taking, stop-outs, or de-risking)

It does NOT measure volume for the day — it measures existing exposure.

### Who’s positioned which way?” (Net %OI over time)

Context matters more than the number itself.

* 📈 **Price ↑ + OI ↑**
  Trend supported by new participation. Healthy continuation.

* 📈 **Price ↑ + OI ↓**
  Rally driven by short covering. Often late-stage or corrective.

* 📉 **Price ↓ + OI ↑**
  New shorts entering. Trend strengthening to the downside.

* 📉 **Price ↓ + OI ↓**
  Long liquidation. Often exhaustion or transition phase.

#### Trading Cues:

* **LevMoney Net %OI falling** → risk appetite cooling (expect more two-way / pullbacks).
* **Dealers strongly negative while price is pushing** → can mean “dealers hedging upside risk” (often supports trend until it exhausts).
* **If LevMoney is extreme**, day trading shifts from breakout-chasing → mean-reversion + liquidity sweeps.



## HOW TO READ THIS (important)

For **NASDAQ-100**:

* **Leveraged Money**

  * extreme long + Long Unwind → ⚠️ distribution risk
  * extreme short + Short Covering → squeeze risk

* **Asset Managers**

  * build-ups = medium-term trend confirmation

* **Dealers**

  * often opposite side; watch for inflection, not direction

* **Regime column**

  * tells you if pressure is **adding** or **releasing**

This already gives you:

* directional bias
* volatility risk
* “buy dips vs fade rips” context

Notes:
- Lev Money is the best proxy for "fast money" positioning.
- Net %OI is the key normalization for cross-market comparability.
- WoW deltas often matter more than absolute levels when anticipating regime shifts.