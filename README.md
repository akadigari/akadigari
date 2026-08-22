# INST414 Final Project

This project looks at Montgomery County 311 requests about voter registration.

## Question

Should these requests stay in one general queue, or should they be split into
groups with different staffing?

## Files

- `Final_Project.ipynb` has all of the cleaning, clustering, and charts.
- `figures/` has the three charts used in the Medium post.

## How to run it

1. Download the course file
   [`filtered_election_requests.xlsx`](https://www.dropbox.com/scl/fi/xzuktij61ezwdz0vo4vnx/filtered_election_requests.xlsx?rlkey=bqtvoyuqvjz8dpyrta7dsjktm&dl=0)
   and put it inside a folder named `data`.
2. Install the packages with `pip install -r requirements.txt`.
3. Open `Final_Project.ipynb` and run every cell from top to bottom.

The notebook uses k-means clustering and compares silhouette scores for
different values of k. The random seed is 414.

The course's
[`request_topic_dictionary.csv`](https://www.dropbox.com/scl/fi/8el6su318disdz6x6nhzd/request_topic_dictionary_all_audit.csv?rlkey=dgf8cgwtonxgpd99lcblsghxu&dl=0)
explains the `readiness_focus` labels. The notebook keeps that label and selects
`registration_status`, then cleans the more detailed `Attached Solution (Topic)`
names before clustering.

## Main result

The model found three groups: front-door information, record updates and
casework, and election-cycle questions. The 25 services used for clustering
contained 2,741 requests.

The course file came from Montgomery County's public
[MC311 Service Requests data](https://data.montgomerycountymd.gov/Government/MC311-Service-Requests/xtyh-brr2/about_data).
The exact filtered Excel file is not included in this repository.
