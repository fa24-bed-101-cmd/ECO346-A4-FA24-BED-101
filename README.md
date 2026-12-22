# ECO346 Assignment 4 | Raahim Ali Imran | FA24-BED-101 | Section A
Code: `code/assignment4.py` (Python). Run from this folder. Focus district: k = 101, Dera Bugti (404).

## Q1
- 126 districts; **126** of 133 map units receive a value
- Districts with fewer than 50 households: **7** (Awaran, Duki, Gwadar, Kohlu, Lasbela, Shaheed Sikandar Abad, Sherani)

## Q2
| Scheme | Minimum | Upper breaks of classes 1 to 5 (%) |
|---|---|---|
| Quantile | 0.66 | 6.37, 9.72, 14.33, 21.06, 58.78 |
| Fisher-Jenks | 0.66 | 7.49, 14.80, 23.03, 31.97, 58.78 |

![Q2](figures/q2_quantile_vs_fisherjenks.svg)

Quantiles put about 25 districts in each color, so the top class stretches from 21.1% to 58.8% and looks widespread. Fisher-Jenks groups similar values, leaving only five districts above 32.0%. I would publish Fisher-Jenks for locating severe food insecurity, because its darkest color isolates the extreme cases.

## Q3
| Province | Food-insecure households (%) |
|---|---|
| Khyber Pakhtunkhwa | 9.0 |
| Punjab (incl. Islamabad) | 12.7 |
| Sindh | 13.8 |
| Balochistan | 20.9 |

![Q3](figures/q3_district_vs_province.svg)

The province map hides large differences within provinces. Punjab's 12.7% looks moderate, yet Layyah is at 41.0%. Balochistan's 20.9% understates Barkhan (49.9%) and badly overstates Qilla Saifullah (3.2%). Help targeted by province averages could miss badly affected districts.

## Q4
- Dera Bugti: **31.9%**, **69** households
- Class: quantile **5**, Fisher-Jenks **4**

It can be colored because it has over 50 households, but readers should know the estimate is imprecise: a rough 95% interval is 19% to 45%, even before allowing for survey clustering. It is clearly high, but its exact class and rank are uncertain.

## Q5
Weaknesses of the quantile map:
1. Classification: the top class (21.1% to 58.8%) combines very different districts.
2. Uncertainty: every estimate looks equally precise, although sample sizes differ greatly.
3. Visual weight: large Balochistan districts dominate the eye regardless of how many households live there.

![Q5](figures/q5_redesign_intervals.svg)

The redesign ranks districts and shows each exact share, sample size and approximate 95% interval. It reveals that many neighboring ranks cannot be reliably separated, and that classes on the map can hide wide uncertainty. Intervals use weight-adjusted sample sizes but ignore clustering, so they are probably too narrow. The redesign gives up geography: readers can no longer see spatial clusters or find a district by location.
