# Problem Set 10: Questions (g)–(j)

**Conventions.** Baselines use full-sample gross returns with the original turnover and daily volume. Net returns are annual. The assignment dates the full sample 1926–2015, but the workbook labels it 1926–2026. We use the workbook's means, including in (g) and (h), which do not name a sample. The assignment calls turnover annual, but the workbook labels it monthly and multiplies costs by 12, so we treat it as monthly. COMBO uses its workbook inputs. Break-even NAV is the fund size at which net return is zero. Fixed cost refers to the model's 11.3 bps charge per dollar traded, independent of trade size. Changes are calculated before rounding, and "pp" means percentage points.

## Question (g)

**Table G. Turnover reduced by 25%, gross returns unchanged**

| Strategy | Net return, baseline (%) | Net return, new (%) | Net return change (pp) | Capacity, baseline ($bn) | Capacity, new ($bn) | Capacity change ($bn) | Capacity change (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| SMB | 1.515 | 1.648 | +0.133 | 132.63 | 297.63 | +165.01 | +124.4 |
| HML | 3.467 | 3.683 | +0.216 | 167.64 | 358.04 | +190.41 | +113.6 |
| UMD | 5.487 | 6.064 | +0.577 | 47.86 | 106.43 | +58.56 | +122.4 |
| COMBO | 2.853 | 3.353 | +0.499 | 24.50 | 58.76 | +34.25 | +139.8 |
| STREV | −0.090 | 2.213 | +2.303 | 0.96 | 3.33 | +2.38 | +248.9 |

*Net returns assume a $1 billion NAV. Capacity is the break-even NAV.*

Net returns improve by 0.13 to 2.30 pp. Costs fall by 27–30%, more than the 25% cut in turnover, because less is traded and smaller trades have less price impact. STREV gains the most because its 300% monthly turnover makes it the most expensive strategy to trade.

Capacity more than doubles for every strategy. A fund can be one-third larger with the same trade sizes, and it can also afford more impact per dollar traded. STREV is the most sensitive. Its break-even impact rises from 21.0 to 28.0 bps, but 11.3 bps is fixed, so the part available for size-related impact grows by much more than one-third. Its capacity rises by 249% but is still only $3.33 billion.

## Question (h)

**Assumption.** The assignment does not specify the units for "0.25 × (original turnover %)." We subtract 0.25 times the turnover value stored in the workbook from the annual gross return, in percentage points. For SMB, this gives 2.0047 − 0.25 × 0.2872 = 1.9329%. The units are ambiguous because the cost formulas treat 0.2872 as 28.72% monthly turnover.

**Table H. Turnover reduced by 25%, gross returns reduced by 0.25 × stored turnover**

| Strategy | Cost saving (pp) | Gross return lost (pp) | Net return, baseline (%) | Net return, new (%) | Net return change (pp) | Capacity, baseline ($bn) | Capacity, new ($bn) | Capacity change ($bn) | Capacity change (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SMB | 0.133 | 0.072 | 1.515 | 1.576 | +0.061 | 132.63 | 279.41 | +146.78 | +110.7 |
| HML | 0.216 | 0.111 | 3.467 | 3.572 | +0.105 | 167.64 | 343.40 | +175.77 | +104.8 |
| UMD | 0.577 | 0.256 | 5.487 | 5.808 | +0.322 | 47.86 | 100.33 | +52.47 | +109.6 |
| COMBO | 0.499 | 0.223 | 2.853 | 3.130 | +0.276 | 24.50 | 53.39 | +28.88 | +117.9 |
| STREV | 2.303 | 0.750 | −0.090 | 1.463 | +1.553 | 0.96 | 2.43 | +1.47 | +153.9 |

*Net return change = cost saving − gross return lost. Net returns assume a $1 billion NAV. Capacity is the break-even NAV.*

The gross return lost is the opportunity cost of trading less. Under this assumption, every strategy saves more in costs than it loses in gross return. Net returns improve by 0.06 to 1.55 pp, and capacity still more than doubles, but both gains are smaller than in (g).

At $1 billion, the tradeoff is most favorable for STREV. Its high price impact means that it keeps 67% of its net return gain from (g), compared with 56% for UMD and 55% for COMBO, 49% for HML, and 46% for SMB. However, STREV's return covers little price impact above the fixed cost, so its capacity is 27% lower than in (g), compared with 4–9% lower for the others. These conclusions depend on the assumed return reduction. If the reduction is instead interpreted as a proportion of the original gross return, net returns fall for all five strategies at a $1 billion NAV. Capacity still increases for the first four strategies, but STREV has no positive break-even capacity.

## Question (i)

**Table I. Daily volume doubled, with original turnover and gross returns**

| Strategy | Net return, baseline (%) | Net return, new (%) | Net return change (pp) | Capacity, baseline ($bn) | Capacity, new ($bn) | Capacity change ($bn) | Capacity change (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| SMB | 1.515 | 1.545 | +0.031 | 132.63 | 265.26 | +132.63 | +100.0 |
| HML | 3.467 | 3.524 | +0.057 | 167.64 | 335.27 | +167.64 | +100.0 |
| UMD | 5.487 | 5.685 | +0.199 | 47.86 | 95.73 | +47.86 | +100.0 |
| COMBO | 2.853 | 3.023 | +0.170 | 24.50 | 49.00 | +24.50 | +100.0 |
| STREV | −0.090 | 1.038 | +1.128 | 0.96 | 1.91 | +0.96 | +100.0 |

*Net returns assume a $1 billion NAV. Capacity is the break-even NAV.*

Capacity exactly doubles for every strategy because impact depends on trade size relative to daily volume. If volume and NAV both double, percentage costs do not change. These equal increases therefore do not show where liquidity matters most. HML gains the most in dollars ($167.64 billion) because it has the largest baseline capacity.

At $1 billion, liquidity matters most for STREV, whose net return rises by 1.13 pp and becomes positive. UMD (+0.20 pp) and COMBO (+0.17 pp) follow, while HML (+0.06 pp) and SMB (+0.03 pp) benefit least. STREV has the highest turnover, and its average monthly trade per stock is 1.30% of one day's volume, compared with 0.13% for SMB. Higher volume reduces only size-related impact. Total costs fall by 15% for STREV but only 6% for SMB, whose costs are 79% fixed, compared with 53% for STREV.

## Question (j)

**Table J. Daily volume doubled, with gross returns reduced by 1/2 (SMB), 1/3 (HML), 1/6 (UMD), 1/3 (COMBO), and 5/6 (STREV)**

| Strategy | Cost saving (pp) | Gross return lost (pp) | Net return, baseline (%) | Net return, new (%) | Net return change (pp) | Capacity, baseline ($bn) | Capacity, new ($bn) | Capacity change ($bn) | Capacity change (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SMB | 0.031 | 1.002 | 1.515 | 0.543 | −0.972 | 132.63 | 54.80 | −77.82 | −58.7 |
| HML | 0.057 | 1.418 | 3.467 | 2.106 | −1.361 | 167.64 | 159.55 | −8.08 | −4.8 |
| UMD | 0.199 | 1.253 | 5.487 | 4.432 | −1.054 | 47.86 | 67.22 | +19.36 | +40.5 |
| COMBO | 0.170 | 1.539 | 2.853 | 1.485 | −1.369 | 24.50 | 18.01 | −6.49 | −26.5 |
| STREV | 1.128 | 6.291 | −0.090 | −5.253 | −5.163 | 0.96 | None | n/a | n/a |

*Net return change = cost saving − gross return lost. Net returns assume a $1 billion NAV. Capacity is the break-even NAV. "None" means there is no positive break-even NAV, so the capacity changes are not defined.*

Here, the opportunity cost is the gross return given up to hold more liquid stocks. At $1 billion, it exceeds the cost saving for every strategy, so all net returns fall. Even STREV saves only 1.13 pp but gives up 6.29 pp.

Liquidity is worth more to larger funds because they have greater price impact. UMD's net return falls by 1.05 pp at $1 billion, but its capacity rises by 40.5% because the benefit of higher volume outweighs its 1/6 return cut. The two effects nearly offset for HML, whose capacity falls by 4.8%. COMBO has the same 1/3 cut, but its return covers less impact above the fixed cost, so its capacity falls by 26.5%. SMB's 1/2 cut reduces its capacity by 58.7%. STREV loses its entire original positive capacity of approximately $0.96 billion. Its 1.26% gross return is below its 4.05% fixed annual trading cost, which higher volume cannot reduce, so it has no positive break-even NAV.
