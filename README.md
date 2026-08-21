# Election Readiness in Montgomery County: Registration Services

INST414 final project. Clusters Montgomery County MC311 registration-related
service requests into operational groups to inform staffing decisions for the
Board of Elections ahead of the 2026 midterm elections.

**Readiness focus:** registration status / voter-record confusion
**Method:** unsupervised learning (k-means, DBSCAN robustness check)
**Stakeholder:** Voter Services Manager, Montgomery County Board of Elections

## Question

Should registration requests be handled as one general queue, or split into
separate tracks with different staffing and turnaround targets?

## Answer

Three groups, not one queue.

| Group | Services | Requests | Share | Phone | Casework | Days to close | Peak month |
|---|---|---|---|---|---|---|---|
| Front-door information | 15 | 2,077 | 75.8% | 99.1% | 1.2% | 0.01 | October |
| Record updates and casework | 7 | 593 | 21.6% | 80.9% | 28.0% | 0.49 | October |
| Election-cycle and results questions | 3 | 71 | 2.6% | 98.6% | 1.4% | 0.00 | March / June |

Casework should have its own route and named owner. The front-door group should
get extra October coverage and clearer web answers.

## Repo layout

```
analysis.py     feature engineering, label consolidation, k-means, DBSCAN, PCA
figures.py      the three figures in the report
data/           filtered_election_requests.xlsx (not committed, see below)
output/         generated CSVs
figures/        generated PNGs
medium_post.md  the written report
```

## Reproducing

```bash
pip install -r requirements.txt
# place filtered_election_requests.xlsx in data/
python figures.py     # runs analysis.py and writes figures/ and output/
```

`RANDOM_STATE = 414` keeps the k-means result stable when the code is rerun in
the same setup.

## Method notes

- **Unit of observation:** one service (`Attached Solution (Topic)`), not one request.
- **Label consolidation:** 42 raw labels → 41 after case/whitespace normalization
  → 30 after a manual merge of labels describing the same service. The merge map
  is `MANUAL_MERGES` in `analysis.py`.
- **Minimum volume:** services with fewer than 5 requests are dropped, because
  share features computed on 1–4 records are unstable. This removes 5 services
  and 11 requests, retaining 2,741 of 2,752 (99.6%).
- **Features (7):** log volume, election-year share, fall share (Sep–Nov),
  primary share (May–Jun), phone share, fulfillment share, mean SLA days.
  All are calculated once per service and standardized with `StandardScaler`.
- **Cluster summaries:** phone, casework, timing, and days-open percentages in
  `cluster_profile.csv` are calculated from individual requests. This prevents
  a 5-request service from counting as much as a 585-request service.
- **k selection:** elbow + silhouette. k=3 scores 0.328, k=2 scores 0.322.
- **Robustness:** DBSCAN (eps=2.0, min_samples=3) finds a large front-door
  group and a smaller casework core, but flags 8 of 25 services as noise. It
  supports the general information-vs.-casework difference, not every k-means
  membership or the full three-group result.

## Why not supervised learning

`Within SLA Windows` is "Yes" on 11,561 of 11,654 records (99.2% one class), and
`# of Days Open` is 0 on 11,250 of 11,654 (96.5%). A majority-class baseline
already scores 0.992, so an SLA-breach classifier could not demonstrate
meaningful lift. Channel and request-type outcomes are similarly degenerate
(97.0% Phone, 93.5% General Information).

## Data

Not committed to this repo. Source file `filtered_election_requests.xlsx`
(11,654 rows × 28 columns) is derived from Montgomery County's public
[MC311 Service Requests dataset](https://data.montgomerycountymd.gov/Government/MC311-Service-Requests/xtyh-brr2/about_data)
and was provided by the course.

## Limitations

MC311 records only residents who contacted the county. Residents who were
confused and never called are not in this data, so low request volume is not
evidence of low confusion. Clustering is descriptive and cannot establish cause.
Zip Code is populated on only 10.4% of records, so no geographic analysis was
performed. The file also does not contain staffing levels, call duration, the
actual queue setup, or whether a resident tried the website before calling.
