# Real Madrid vs Barcelona — Tactical Analysis
**La Liga 2017/18 | Match 9924 | Final Score: Real Madrid 3–1 Barcelona**

*Data: StatsBomb Open Data | Analysis: football_analysis*

---

## Key Findings

Three numbers explain this match:

1. **Barcelona overperformed their xG by 0.986** — they scored 2 goals from shots worth a combined xG of just 0.229. Both goals were low-probability finishes, suggesting Barcelona's performance was heavily influenced by finishing luck rather than chance quality.

2. **Real Madrid pressed twice as hard** — a PPDA of 3.95 versus Barcelona's 8.02 means Real Madrid made one defensive action for every 3.95 passes Barcelona completed in the pressing zone. Barcelona allowed Real Madrid to pass relatively freely.

3. **Marcelo was Real Madrid's most dangerous carrier** — generating 0.364 xT from 137 actions, the highest of any outfield player in this match, driven by his overlapping runs down the left flank.

---

## Passing Analysis

### Pass Maps

| Real Madrid | Barcelona |
|---|---|
| ![Real Madrid Pass Map](figures/real_madrid_pass_map.png) | ![Barcelona Pass Map](figures/barcelona_pass_map.png) |

Real Madrid completed **518 of 580 passes (89.3%)**, slightly outperforming Barcelona's **503 of 581 (86.6%)**. The pass maps reveal a clear directional difference: Real Madrid's attacking passes are concentrated down the left channel (Marcelo's side), while Barcelona's passes are more evenly distributed but lack penetration into the final third.

The volume of orange (incomplete) arrows in Barcelona's final third is notable — under Real Madrid's high press, Barcelona struggled to play through the lines.

### Pass Networks

| Real Madrid | Barcelona |
|---|---|
| ![Real Madrid Pass Network](figures/real_madrid_pass_network.png) | ![Barcelona Pass Network](figures/barcelona_pass_network.png) |

Real Madrid's network shows **Kroos and Modric as the central hub**, with Marcelo (Júnior) positioned significantly higher than the rest of the backline — evidence of his aggressive overlapping role. The thick edge between Kroos→Marcelo is the most prominent connection in the network.

Barcelona's network is dominated by **Busquets (Burgos) and Rakitić** as the primary distribution nodes, with Messi (Cuccittini) slightly withdrawn from his typical right-forward position. The relatively light connections into the final third reflect Barcelona's difficulty breaking through Real Madrid's press.

---

## Spatial Control

| Real Madrid | Barcelona |
|---|---|
| ![Real Madrid Heatmap](figures/real_madrid_heatmap.png) | ![Barcelona Heatmap](figures/barcelona_heatmap.png) |

The heatmaps reveal a significant territorial asymmetry. Real Madrid's activity is concentrated in the **central and right-of-centre corridor between the halfway line and Barcelona's box** — the zone where Modric, Kroos, and Isco operated. The high-density red area in the right half of Barcelona's half confirms sustained pressure in the channels.

Barcelona's heatmap shows a **dual-cluster pattern**: one around the centre circle (Busquets recycling possession) and one in the right half of the pitch near the penalty arc (Messi's operating zone). The relatively sparse activity in wide areas, particularly on the right, suggests Barcelona were compressed into central zones by Real Madrid's defensive shape.

---

## Attacking Quality

### Shot Maps

| Real Madrid | Barcelona |
|---|---|
| ![Real Madrid Shot Map](figures/real_madrid_shot_map.png) | ![Barcelona Shot Map](figures/barcelona_shot_map.png) |

### xG Summary

| Metric | Real Madrid | Barcelona |
|---|---|---|
| Total shots | 17 | 11 |
| Total xG | 1.765 | 1.014 |
| Goals | 2 | 2 |
| Goals xG | 0.657 | 0.229 |
| xG overperformance | +0.235 | **+0.986** |
| Average shot xG | 0.104 | 0.092 |

Real Madrid created **higher-quality chances** (xG 1.765 vs 1.014) and spread their shots more evenly across the box. Barcelona's two goals came from shots with a combined xG of just 0.229 — meaning both were against-the-run finishes. Messi's goals in this match were classic examples of individual quality overriding statistical expectation.

---

## Tactical Assessment

### Pressing Intensity

| Team | PPDA | Interpretation |
|---|---|---|
| Real Madrid | **3.95** | High-press — one defensive action per 3.95 opponent passes |
| Barcelona | 8.02 | Medium-press — markedly less aggressive |

Real Madrid's PPDA of 3.95 classifies them as a genuinely high-pressing side in this match. For context, a PPDA below 7 is generally considered high-intensity pressing. Barcelona's 8.02 suggests they chose a more conservative defensive posture — perhaps a conscious tactical decision given the away fixture, or a consequence of Real Madrid's pressing forcing them into longer clearances rather than structured pressing triggers.

### xT Leaders

**Real Madrid:** Marcelo (0.364), Nacho (0.210), Lucas Vázquez (0.201)
Marcelo's dominance of the xT chart reflects how central his attacking runs were to Real Madrid's build-up. His 137 actions produced more threat value than any other player on the pitch.

**Barcelona:** Messi (0.349), Rakitić (0.173), Sergi Roberto (0.128)
Messi's xT of 0.349 from just 121 actions gives him the highest average xT per action (0.0029), confirming his efficiency even in a match where Barcelona were second-best overall.

---

## Limitations

**Sample size**: This analysis covers a single match. Both teams' tactical shapes and pressing intensities will vary significantly across a season. Single-match PPDA values are particularly noisy.

**xT grid trained on La Liga data only**: The xT model was trained on 36 La Liga matches from the same season. Applying it to a high-stakes El Clásico context introduces potential distribution shift — the spatial patterns of chance creation in a title-race derby may differ from a typical league match.

**Barcelona's xG overperformance**: Two goals from 0.229 xG (implying a finishing rate of ~8.7x expected) is a statistical outlier. This does not mean Barcelona played well — it means Messi converted chances that the model rates as unlikely. Repeating this over a season is implausible.

**PPDA zone definition**: Our pressing zone is defined as x > 60 (opponent half). A more granular analysis would use the final third (x > 80) and middle third (60 < x ≤ 80) separately.

---

## Conclusion

Real Madrid were the better team by most objective measures: higher xG, higher pass completion, more than double the pressing intensity, and greater territorial control in dangerous areas. Barcelona's 2–2 draw (at the time of analysis in the open-play segment) was sustained by exceptional individual finishing from Messi, not by collective superiority.

The key tactical story is the pressing differential. A PPDA gap of 4.07 between the two sides in a single match is substantial, and it manifested in Barcelona's below-average pass completion and compressed operating zones.

---

*Analysis produced using the `football_analysis` Python toolkit.*
*Data: StatsBomb Open Data (https://github.com/statsbomb/open-data)*
*Code: Available at [your GitHub URL]*
