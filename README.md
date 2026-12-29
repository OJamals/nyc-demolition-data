# New York City demolition filings and first permits

How many full demolition applications reach a first permit within 90 days? Which boroughs have the most recent approvals without a recorded permit? The four tables here summarize one NYC DOB NOW dataset for people who want to answer those questions without downloading individual records.

[Land More Work](https://landmorework.com/) publishes the [current report and methodology](https://landmorework.com/nyc-demolition-report?ref=github-data#method). The underlying source is [DOB NOW job application filings on NYC Open Data](https://data.cityofnewyork.us/d/w9ak-ipjd). The monthly table covers all applicant types. The other three tables use a contractor filter. The city does not produce these tables.

## The latest monthly edition

<!--edition-->
The [November 2026 edition](https://landmorework.com/nyc-demolition-statistics?edition=2026-11) counted 125 initial full demolition filings across NYC, compared with 144 in the same month a year earlier. The latest 12 months had 1,746 filings, compared with 1,650 in the preceding 12 months. An application alone cannot establish that work began.
<!--/edition-->

The [monthly feed](https://landmorework.com/nyc-demolition-monthly.xml) announces new editions. Each edition links to a dated CSV and the underlying public query. The [weekly feed](https://landmorework.com/feed.xml) covers the separate contractor sample.

## Choose a table

| CSV | One row represents | How to read it |
| --- | --- | --- |
| [Citywide counts](monthly.csv) | A calendar month across all applicant types | Compare the same month a year apart. Each of the 24 rows includes all five boroughs, the city total, the retrieval date and the edition link. |
| [First permit timing](first-permit.csv) | A borough or the NYC total | Divide `by_90` by `filings` to measure the share with a permit recorded within 90 days. Skip zero denominators. |
| [Borough activity](boroughs.csv) | A borough over 28 days | Compare filing and approval counts with the preceding 28 days. A filing and its later approval can appear in different periods. |
| [Weekly counts](weeks.csv) | One completed Monday through Sunday | The eight rows run from newest to oldest. Later city revisions can change past counts. |

All dates are calendar dates in YYYY-MM-DD format. The files contain counts and timing statistics only. Git history preserves earlier releases.

## How to interpret the figures

The monthly series counts distinct initial job filing numbers marked for full demolition, across all applicant types. Each edition freezes the values the day the source is read. Later data may reflect corrections.

The separate contractor sample uses initial full demolition filings with the GC applicant code and a recognizable business name. The name filter may omit sole proprietors. A permit signals a recorded administrative milestone. The records do not establish a work start date, an open bid or a decision to hire a hauler.

The [first permit comparison](https://landmorework.com/nyc-demolition-report?ref=github-data#timing) uses a separate 180-day filing window. Every filing has at least 90 complete calendar days of follow-up in the snapshot. The 30, 60 and 90 day columns are cumulative. A filing without a recorded permit still counts in the denominator. The median is conditional on a permit within 90 days. An empty cell means there were no qualifying durations. Avoid adding the All NYC row to the borough rows.

For example, in the April 2 through September 28, 2026 filing group, 68 of 209 qualifying applications reached a recorded first permit by day 90. That is 32.5%. The conditional median for those 68 was 68 days. The current CSV moves forward as the city updates its records.

In the borough table, `awaiting_permit` counts applications with a recent filing under review or a recent approval and no first permit date. `approved_awaiting_permit` is a subset of that count. `business_names` counts distinct business labels within a borough. A business can appear in several boroughs.

## Refresh and citation

The weekly job reads the [public aggregate JSON](https://landmorework.com/nyc-demolition-data.json) and [citywide CSV](https://landmorework.com/nyc-demolition-statistics.csv). It checks the dates and totals and writes only the named aggregate columns. A monthly summary links to the edition used for the counts. Run `python3 refresh.py` with Python 3.10 or newer to reproduce the files. No credentials or dependencies are needed.

When citing a number, include the filing window, source and retrieval date. Use a GitHub commit permalink to preserve the exact version. Review [the City of New York’s terms](https://www.nyc.gov/main/terms-of-use) when reusing city records.
