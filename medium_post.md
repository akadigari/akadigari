# Montgomery County's Voter Registration Help Line Is Really Three Help Lines

### What 2,752 county service records say about how the Board of Elections should prepare for the 2026 election

---

If you live in Montgomery County and you are confused about your voter registration, you might contact 311. Since July 2012, the county has logged 2,752 registration-related requests. They range from checking a registration to removing a deceased family member from the voter rolls.

This project asks whether treating these requests as one general queue makes sense. The data suggests it does not.

## The stakeholder and the question

The stakeholder is the **Voter Services Manager** at the Montgomery County Board of Elections. Before the 2026 election, this manager has to decide how many people to put on the phones, when to put them there, and whether some requests should be handled differently.

**The question: should registration requests stay in one general queue, or split into separate tracks with different staffing?**

To answer it I grouped registration services by how they actually behave. Not by what they are called, but by when the requests arrive, how residents send them in, and whether the request is a question or a piece of work.

## The data

Everything here comes from one file with 11,654 election-related MC311 service requests. The course instructor filtered it from Montgomery County's public MC311 dataset. Each row is one service request. I loaded the Excel file with `pandas.read_excel()` and selected the 2,752 rows where `readiness_focus` was `registration_status`. That is 23.6% of the file. These requests cover registration checks, address and name changes, voter notification cards, record maintenance, and party affiliation.

The records run from July 2012 through July 1, 2026.

**What I had to clean up.** The file had 42 different service labels inside my focus area, and several of them described the same service. "Voter Registration Fax Number" and "Voter Registration fax number" differ only in capitalization. "Updating Voter Registration Information" and "Updating Voter Registration Information (name, address, party affiliation)" are the same service written two ways. I ran an automatic pass to catch capitalization and spacing duplicates, then a manual pass for the ones that needed judgment. That took 42 labels down to 30.

I then dropped services with fewer than 5 total requests. When a service has 2 requests, its "percent by phone" is either 0% or 100%, and that noise would drag the grouping around. Dropping them removed 5 services but only 11 requests, so I kept 2,741 of 2,752 records, or 99.6%.

**What I could not use.** This mattered because it changed what I could study.

Zip Code is filled in on only 1,211 of 11,654 records, and on only 424 of my 2,752 registration records. Any map or neighborhood analysis would quietly throw away 85% of the data, so I did not do one. The district and council columns have the same problem.

I also decided not to do a "which requests will be late" model. Of 11,654 requests, only 93 missed the county's service level agreement window. That is 0.8%. A model that guessed "on time" every time would already be 99.2% accurate. That accuracy would be misleading, so I used unsupervised learning instead. This method looks for patterns without needing a correct label to learn from.

## The analysis

I built a feature matrix: 25 rows, one per service, and 7 columns describing each service's behavior.

- **log volume**, how much demand it generates
- **election-year share**, how much of it lands in even-numbered federal election years
- **fall share**, how much lands in September through November
- **primary share**, how much lands in May and June, used as a simple primary-period measure
- **phone share**, how much comes by phone instead of web
- **fulfillment share**, how much is actual casework instead of an information question
- **mean SLA days**, the turnaround target the county itself assigns

I standardized all seven so a percentage on a 0 to 1 scale would not be drowned out by a volume count in the hundreds. Then I ran k-means clustering.

To pick the number of groups I used the elbow method and silhouette scores. Three groups scored highest (silhouette 0.328), just ahead of two (0.322). I went with three.

The clustering used one row per service. The percentages below use the 2,741 individual requests that stayed in the analysis, so a large service counts more than a small one.

![PCA plot showing the three service groups](figures/fig1_pca_clusters.png)

*Figure 1. The first two PCA axes show 59.6% of the differences among the 25 services. The groups overlap, but the casework services are mostly separated from the front-door questions.*

## What came out: three groups, not one queue

**Group 1: Front-door information.** This group has 15 services and 2,077 requests, or 75.8% of the requests used for clustering. It is 99.1% phone and only 1.2% casework. It stayed open for 0.01 days on average. It also surges in October, when 26.4% of its total requests arrived.

These are the big ones: "who are my elected representatives" (585 requests), "verification of voter registration" (555), and "how do I register to vote" (457). They are repeatable lookup questions.

**Group 2: Record updates and casework.** This group has 7 services and 593 requests, or 21.6%. It is 80.9% phone, but casework is much more common here. Casework makes up 28.0% of its requests, compared with 1.2% in group 1. It stayed open for 0.49 days on average, compared with 0.01 days for group 1.

Its members are the ones that involve doing something to a record: updating registration information (364 requests), voter notification card replacement (141), removing a registered voter (28), and removing a deceased family member from the rolls (23).

**Group 3: Election-cycle and results questions.** This group has 3 services and 71 requests, or 2.6%. It is small, but it has the clearest timing pattern. About 98.6% of its requests came in an election year, and 36.6% came in May or June. It had no requests in September or October. Its three services are Board of Elections 2016 Presidential Election (32 requests), Election Results (23), and Board of Elections 2014 Gubernatorial Primary (16).

![Line chart showing the monthly pattern for each group](figures/fig2_monthly_by_cluster.png)

*Figure 2. Front-door and casework requests peak in October. Election-cycle questions peak in March and June instead.*

## What I am recommending

**One. Give casework its own route.** Group 2 is about a fifth of the volume, and casework is much more common there than in the other groups. If these requests share the same staff as the 2,077 front-door questions, they may compete for attention when phone volume is high. The manager should give casework a named owner and a clear turnaround target.

**Two. Staff group 1 for an October surge.** More than a quarter of front-door volume arrives in one month. The 25 services used for clustering had 447 requests in 2016 but only 38 in 2025. This is a predictable spike, so the manager should plan extra coverage before October instead of using the peak to set year-round staffing.

![Bar chart showing registration requests by year](figures/fig3_yearly_cycle.png)

*Figure 3. Registration requests are higher in federal election years. The 2026 total is partial and only runs through July 1.*

**Three. Improve web answers before October.** Many are repeatable lookup questions, but 99.1% arrived by phone. This suggests the county should make its online answers easier to find. The top three services made up 1,597 requests.

**Four. Stop treating group 3 as a fall problem.** Election-results questions arrive in primary season and disappear in September and October. Whatever staffing group 3 gets should be scheduled in the spring.

## How I checked myself

I ran DBSCAN, a different clustering method that does not need a set number of groups, as a check. It found one front-door group and a smaller casework core, but it marked 8 of the 25 services as noise. The noise included the two largest record-update services and all three election-cycle services. This supports a general difference between information questions and casework, but it does not confirm every k-means membership or the full three-group split.

The silhouette score was only 0.328, so the groups overlap. The score for two groups was close at 0.322.

I used a fixed random seed (414) so the k-means result stays the same when this code is rerun in the same setup.

I used Claude and Codex to help organize parts of the code and draft. I did not accept the output without checking it. I reran the full analysis, compared the statements with the saved CSV files, corrected the percentages so they count individual requests, and reviewed the manual label merges before using the results.

## What this cannot tell you

MC311 only records people who picked up the phone or filled out a form. Residents who were confused about their registration and never called, or gave up, or asked a neighbor, are completely invisible here. A service with low volume is not proof that people are not confused about it. It might mean they did not know to ask.

Clustering is also descriptive. It shows that these services behave alike, but it does not prove why. Group 3 has only 71 requests, so its timing pattern could change with more data.

The file also does not show staffing levels, call length, the actual queue setup, or whether a resident tried the website before calling. Because of that, the Board of Elections should review these groups with staff and test the routing changes before making them permanent.

---

*Code, figures, and derived outputs for this analysis: [GitHub repository](https://github.com/akadigari/akadigari/tree/inst414-election-readiness)*

*Data source: [Montgomery County MC311 Service Requests](https://data.montgomerycountymd.gov/Government/MC311-Service-Requests/xtyh-brr2/about_data), filtered to election-related records for INST414 at the University of Maryland.*
