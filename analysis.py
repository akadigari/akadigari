"""
INST414 Final Project - Election Readiness in Montgomery County
Focus: Registration status / voter-record confusion
Method: Unsupervised learning (k-means, with DBSCAN robustness check)

Author: Ayush Kadigari
Course: INST414-WB21, Summer II 2026

Run:  python analysis.py
Input:  data/filtered_election_requests.xlsx
Output: output/*.csv, figures/*.png
"""

import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

RANDOM_STATE = 414
FOCUS = "registration_status"
MIN_VOLUME = 5
ELECTION_YEARS = {2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026}

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "filtered_election_requests.xlsx")
OUT = os.path.join(HERE, "output")
FIG = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)


# ----------------------------------------------------------------------
# 1. Load and filter
# ----------------------------------------------------------------------
def load():
    df = pd.read_excel(DATA)
    print(f"full file: {df.shape[0]:,} rows x {df.shape[1]} cols")
    df["dt"] = pd.to_datetime(df["Opened"], format="%m/%d/%Y %I:%M:%S %p")
    df["year"] = df["dt"].dt.year
    df["month"] = df["dt"].dt.month
    r = df[df["readiness_focus"] == FOCUS].copy()
    print(f"{FOCUS}: {len(r):,} rows "
          f"({len(r)/len(df):.1%} of file), "
          f"{r['Attached Solution (Topic)'].nunique()} raw service labels")
    print(f"date range: {r['dt'].min():%Y-%m-%d} to {r['dt'].max():%Y-%m-%d}")
    return df, r


# ----------------------------------------------------------------------
# 2. Consolidate duplicate service labels
#    Two passes: (a) automatic - normalize case/whitespace/punctuation,
#                (b) manual - labels that are the same service worded differently
# ----------------------------------------------------------------------
MANUAL_MERGES = {
    # same service, one label spells out the fields it covers
    "Updating Voter Registration Information (name, address, party affiliation)":
        "Updating Voter Registration Information",
    # same service, words reordered
    "Removal from Voting Rolls for Deceased Family Member":
        "Removal of Deceased Family Member from Voting Rolls",
    # same service, one label has a trailing "Question"
    "Re-register To Vote Before Each Election Question":
        "Re-register To Vote Before Each Election",
    # deadline questions, three labels
    "Voter Registration Voter Registration Deadline":
        "Voter Registration and Voter Registration Deadline",
    "Register to Vote Deadline":
        "Voter Registration and Voter Registration Deadline",
    # "how do I register" split across two labels
    "How to Register to Vote": "Register to Vote",
    # "who represents me" lookup, three labels
    "Elected Officials, District and Local Elected Representatives for Maryland":
        "Maryland and Local Elected Representatives",
    "Find Montgomery County Resident's Legislative District and Elected Representatives":
        "Maryland and Local Elected Representatives",
    # election results, four labels differing only by which election
    "Election Results for Past Elections": "Election Results",
    "Election Results for 2018 Primary and for Past Elections": "Election Results",
    "Election Results for 2018 General Election": "Election Results",
}


def consolidate(r):
    raw = r["Attached Solution (Topic)"]
    n_raw = raw.nunique()

    # pass (a): case / whitespace normalization catches exact duplicates
    key = raw.str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
    canon = raw.groupby(key).agg(lambda s: s.value_counts().idxmax())
    svc = key.map(canon)
    n_auto = svc.nunique()

    # pass (b): manual merges
    svc = svc.replace(MANUAL_MERGES)
    r = r.assign(svc=svc)
    n_final = svc.nunique()

    print(f"\nservice labels: {n_raw} raw -> {n_auto} after case normalization "
          f"-> {n_final} after manual merge")
    return r


# ----------------------------------------------------------------------
# 3. Feature matrix: one row per service
# ----------------------------------------------------------------------
FEATURES = ["log_volume", "elec_yr_share", "fall_share", "primary_share",
            "phone_share", "fulfillment_share", "mean_sla_days"]


def build_features(r):
    r = r.copy()
    r["is_elec"] = r["year"].isin(ELECTION_YEARS)
    r["is_fall"] = r["month"].isin([9, 10, 11])       # general-election run-up
    r["is_primary"] = r["month"].isin([5, 6])         # Maryland primary season

    g = r.groupby("svc")
    feat = pd.DataFrame({
        "volume": g.size(),
        "elec_yr_share": g["is_elec"].mean(),
        "fall_share": g["is_fall"].mean(),
        "primary_share": g["is_primary"].mean(),
        "phone_share": g["Source"].apply(lambda s: (s == "Phone").mean()),
        "fulfillment_share": g["Request Type"].apply(
            lambda s: (s == "Service Request - Fulfillment").mean()),
        "mean_sla_days": g["Attached Solution SLA Days"].mean(),
        "mean_days_open": g["# of Days Open"].mean(),
    })
    feat["log_volume"] = np.log1p(feat["volume"])

    # drop very small services: a share computed on 1-4 requests is unstable
    kept = feat[feat["volume"] >= MIN_VOLUME].copy()
    dropped = feat[feat["volume"] < MIN_VOLUME]
    print(f"\nfeature matrix: {feat.shape[0]} services -> "
          f"{kept.shape[0]} after MIN_VOLUME={MIN_VOLUME} "
          f"(dropped {dropped.shape[0]} services / {int(dropped['volume'].sum())} requests)")
    print(f"kept {int(kept['volume'].sum()):,} of {int(feat['volume'].sum()):,} "
          f"requests ({kept['volume'].sum()/feat['volume'].sum():.1%})")
    return kept, dropped


# ----------------------------------------------------------------------
# 4. Choose k (elbow + silhouette), fit k-means
# ----------------------------------------------------------------------
def choose_k(X, kmax=8):
    rows = []
    for k in range(2, kmax + 1):
        km = KMeans(n_clusters=k, n_init=50, random_state=RANDOM_STATE).fit(X)
        rows.append({"k": k,
                     "inertia": round(km.inertia_, 1),
                     "silhouette": round(silhouette_score(X, km.labels_), 3)})
    tbl = pd.DataFrame(rows)
    print("\nchoosing k:")
    print(tbl.to_string(index=False))
    return tbl


def build_request_profile(r: pd.DataFrame, feat: pd.DataFrame):
    """Summarize each cluster using individual requests, not service averages."""
    service_to_cluster = feat["cluster"].to_dict()
    clustered = r[r["svc"].isin(service_to_cluster)].copy()
    clustered = clustered.assign(
        cluster=clustered["svc"].map(service_to_cluster),
        is_elec=clustered["year"].isin(ELECTION_YEARS),
        is_fall=clustered["month"].isin([9, 10, 11]),
        is_primary=clustered["month"].isin([5, 6]),
        is_phone=clustered["Source"].eq("Phone"),
        is_fulfillment=clustered["Request Type"].eq(
            "Service Request - Fulfillment"
        ),
    )

    prof = clustered.groupby("cluster").agg(
        services=("svc", "nunique"),
        requests=("svc", "size"),
        elec_yr_share=("is_elec", "mean"),
        fall_share=("is_fall", "mean"),
        primary_share=("is_primary", "mean"),
        phone_share=("is_phone", "mean"),
        fulfillment_share=("is_fulfillment", "mean"),
        mean_sla_days=("Attached Solution SLA Days", "mean"),
        mean_days_open=("# of Days Open", "mean"),
    )
    prof["request_share"] = prof["requests"] / prof["requests"].sum()
    prof["cluster_name"] = prof.index.map(LABELS)
    prof = prof.reset_index()[
        [
            "cluster",
            "cluster_name",
            "services",
            "requests",
            "request_share",
            "elec_yr_share",
            "fall_share",
            "primary_share",
            "phone_share",
            "fulfillment_share",
            "mean_sla_days",
            "mean_days_open",
        ]
    ]
    return clustered, prof.round(3)


# Cluster names assigned after inspecting the profiles and members below.
# Clusters are renumbered by descending request volume, so 0 is always the largest.
LABELS = {0: "Front-door information",
          1: "Record updates and casework",
          2: "Election-cycle and results questions"}


def main():
    df, r = load()
    r = consolidate(r)
    feat, dropped = build_features(r)

    scaler = StandardScaler()
    X = scaler.fit_transform(feat[FEATURES])

    k_tbl = choose_k(X)
    k_tbl.to_csv(os.path.join(OUT, "k_selection.csv"), index=False)

    K = 3
    km = KMeans(n_clusters=K, n_init=50, random_state=RANDOM_STATE).fit(X)
    feat["cluster"] = km.labels_

    # DBSCAN robustness check
    db = DBSCAN(eps=2.0, min_samples=3).fit(X)
    feat["dbscan"] = db.labels_
    n_noise = int((db.labels_ == -1).sum())
    print(f"\nDBSCAN (eps=2.0, min_samples=3): "
          f"{len(set(db.labels_)) - (1 if -1 in db.labels_ else 0)} clusters, "
          f"{n_noise} of {len(feat)} services flagged as noise")

    # PCA for plotting
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coords = pca.fit_transform(X)
    feat["pc1"], feat["pc2"] = coords[:, 0], coords[:, 1]
    print(f"PCA explained variance: PC1 {pca.explained_variance_ratio_[0]:.1%}, "
          f"PC2 {pca.explained_variance_ratio_[1]:.1%} "
          f"(total {pca.explained_variance_ratio_[:2].sum():.1%})")

    # relabel clusters by descending volume so cluster 0 is always the biggest
    order = feat.groupby("cluster")["volume"].sum().sort_values(ascending=False).index
    remap = {old: new for new, old in enumerate(order)}
    feat["cluster"] = feat["cluster"].map(remap)
    feat["cluster_name"] = feat["cluster"].map(LABELS)

    # This profile uses individual requests. The clustering itself still uses
    # one row per service in the feature matrix above.
    r2, prof = build_request_profile(r, feat)
    print("\nrequest-weighted cluster profile:")
    print(prof.to_string(index=False))

    print("\nmembers:")
    for c in sorted(feat["cluster"].unique()):
        sub = feat[feat["cluster"] == c].sort_values("volume", ascending=False)
        print(f"\n  cluster {c} - {LABELS[c]} "
              f"({len(sub)} services, {int(sub['volume'].sum()):,} requests)")
        for name, row in sub.iterrows():
            print(f"    {int(row['volume']):4d}  {name}")

    feat.sort_values(["cluster", "volume"], ascending=[True, False]).to_csv(
        os.path.join(OUT, "service_clusters.csv"))
    prof.to_csv(os.path.join(OUT, "cluster_profile.csv"), index=False)
    dropped.to_csv(os.path.join(OUT, "dropped_small_services.csv"))

    # monthly demand by cluster, for the seasonality figure
    monthly = pd.crosstab(r2["month"], r2["cluster"])
    monthly.to_csv(os.path.join(OUT, "monthly_by_cluster.csv"))
    print("\nrequests by month and cluster:")
    print(monthly.to_string())

    yearly = pd.crosstab(r2["year"], r2["cluster"])
    yearly.to_csv(os.path.join(OUT, "yearly_by_cluster.csv"))
    return feat, prof, monthly, yearly, k_tbl


if __name__ == "__main__":
    main()
