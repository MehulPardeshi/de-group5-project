# Data Engineering Project: Section C2, Group 5

Course project for 95-815 Data Engineering (Fall 2026, Mini 2), worth 30% of the course grade.

We are building an end-to-end data pipeline that answers a real-world problem: acquire, store, clean, integrate, serve, analyze.

**Topic:** how much of US flight delay is really caused by weather?

## Team

| Name | GitHub | Role |
| --- | --- | --- |
| Mehul Pardeshi | @MehulPardeshi | Project manager; OurAirports data, database setup, serving tables |
| Joshua Kalakoti | @JoshuaKalakoti | NOAA Storm Events data; Google Doc owner |
| Sowmya Rajesh | @Sowmya-Rajesh | BTS flight data; team communication |
| Yang Lin | @yanglin4ni | NOAA daily weather data (JSON) |

## Deadlines

Late project submissions are not accepted, and late passes do not apply. If this table and Canvas ever disagree, Canvas wins.

| Date | What | Weight | Status |
| --- | --- | --- | --- |
| Mon, Nov 9, 11:59 pm | **Milestone 1:** proposal PDF, 1-2 pages | 1% | Graded 20/20 |
| Mon, Nov 23, 11:59 pm | **Milestone 2:** PDF, 3-4 pages, plus 5-minute video | 4% | Graded 40/40 |
| Wed, Dec 9, 5:30-8:30 pm | **Milestone 3:** 15-minute live presentation, everyone in person; final report, code and video walkthrough on Canvas by 11:59 pm | 20% | Presenting Dec 9; tracker [#107](../../issues/107) |
| To be announced | Individual peer evaluation | 5% | |

**Milestone 3:** the pipeline, serving tables and all four questions are done. Each [analysis/](analysis) folder has its query, charts and write-up:
- **Q1:** extreme weather directly causes 6.4% of delay minutes (at most 27.7% counting weather inside air-traffic delays).
- **Q2:** 83.7% of weather-delay minutes fell on days NOAA measured bad weather, but only 50.3% of those days met our rule.
- **Q3:** at the same airport on the same bad days, Delta, United and Republic have the fewest delays; regional airlines cancel almost twice as often.
- **Q4:** after severe weather, the busiest airports are back to their usual delay rate in a median of 2 days (DEN) to 5 days (ATL).

Video walkthrough (CMU login): https://drive.google.com/file/d/12pxZEOAMEdCyibUgQVlOgTwPkUM3B8BI/view?usp=sharing

## Data sources

All four datasets are public. Downloads stay out of git (in `data/` or the databases).

| Dataset | Owner | Direct link | Stored in |
| --- | --- | --- | --- |
| BTS Reporting Carrier On-Time Performance (monthly zips, Jan 2025 – Aug 2026) | Sowmya | https://www.transtats.bts.gov/PREZIP/ | PostgreSQL |
| NOAA daily weather (GHCND, via the Climate Data Online API) | Henry | https://www.ncei.noaa.gov/cdo-web/webservices/v2 | MongoDB Atlas (raw JSON), PostgreSQL (flattened) |
| NOAA Storm Events (details files) | Joshua | https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/ | PostgreSQL |
| OurAirports (`airports.csv`) | Mehul | https://ourairports.com/data/ | PostgreSQL |

Each folder's `notes.md` under [pipeline/](pipeline) has the exact files, download dates and row counts.

## Where things live

| What | Where |
| --- | --- |
| What to do now | The pinned [Milestone 3 tracker](../../issues/107) |
| Tasks and deadlines | [Issues](../../issues) and the [project board](https://github.com/users/MehulPardeshi/projects/2) |
| Progress by milestone | [Milestones](../../milestones) |
| Meeting agendas and minutes | [Our shared Google Doc](https://docs.google.com/document/d/1ZRghN_Yd0TvMPLkODDwQJpOp_zMgrPgINymwyh_op-E/edit) (team and teaching staff only; required by the course and reviewed for grading) |
| Code and SQL | [pipeline/](pipeline), one folder per dataset, plus `serving/` |
| Answers to our four questions | [analysis/](analysis), one folder per question |
| Data quality issues | [docs/data_quality_log.md](docs/data_quality_log.md) |
| Group chat | WhatsApp |
| Questions for Claude or Codex | Ask it to read [AGENTS.md](AGENTS.md) first. |

## Running the pipeline

1. Set up the databases ([Getting set up](#getting-set-up)).
2. Run each dataset's scripts, then the airport bridge, the integration scripts and `serving.sql`, in the order in [pipeline/README.md](pipeline/README.md#rebuilding-the-whole-database-on-one-machine). Each folder's README says what its files do.
3. Run the query and chart script in each [analysis/](analysis) folder.

Diagrams of the layers and the serving tables are in [docs/diagrams/](docs/diagrams).

## How we work

1. **Every piece of work is an issue** with one owner and a due date. Use **New issue → Task**.
2. **Pick up work** by assigning yourself and moving the card to In Progress on the board.
3. **Contribute through pull requests.** Don't push to `main`. Put your work on a branch and open a pull request with `Closes #<issue number>`, or `Part of #<issue number>` if the task isn't finished. This covers written work as well as code. You can do it all on the GitHub website: see [proposal/ideas](proposal/ideas/README.md) for the steps.
4. **One teammate reviews** each pull request before it's merged.
5. **Discuss on the issue or pull request**, so decisions stay findable.
6. **Stuck?** Add the `blocked` label and say so in WhatsApp. Early warnings give us more options.
7. **We meet online at least weekly**, and minutes go in the Google Doc. Pull requests don't replace this, because the course grades the meeting record. The final presentation on Dec 9 is in person.

## Getting set up

1. Follow [pipeline/setup](pipeline/setup/README.md): install Docker Desktop, copy `.env.example` to `.env`, and run `docker compose up -d`.
2. Get the MongoDB link from Mehul privately (Yang needs it most). Git ignores `.env`.
3. `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`, then run `pipeline/setup/check_connections.py`.
4. Work in your own folder (`pipeline/<your dataset>/` or `analysis/q<n>_.../`), and open a pull request when a step works.

## AI use

As listed on the acknowledgments slide of our final presentation:

| Who | AI help |
| --- | --- |
| Mehul Pardeshi | Used Claude, an AI assistant, to help draft the slides, the report and the code for the airport bridge, serving tables, Q1 and diagrams; to assemble the video; to fix the Q4 SQL; and to manage the project on GitHub. |
| Yang (Henry) Lin | Used AI to help create slides and correct grammar in the script. |
| Sowmya Rajesh | Used Claude to help draft her slides and proofread content. |
| Joshua Kalakoti | Used Claude to help draft the Q4 SQL, Python and README, his slides, and to manage his tasks. |

Commits made with Claude's help carry a `Co-Authored-By: Claude` line. All data and results come from the real public datasets above.

## Ground rules

- **Never commit** passwords, API keys, AWS credentials or `.env` files.
- **Never commit datasets.** They live in PostgreSQL or MongoDB, and the `data/` folder is ignored by git.
- **Real data only.** Fabricating data is an automatic project failure.
- **Acknowledge any AI help.** The team first decided not to use AI tools for graded work (Nov 10). The teaching team later allowed AI help as long as it is acknowledged, so every use is listed below, in the final report and on the presentation's acknowledgments slide.
