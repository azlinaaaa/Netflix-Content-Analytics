# Netflix Content Intelligence
**Portfolio strategy & title discovery** · Norazlina Binti Mohd Shariff · Independent case study

Should a streaming team review movie or TV discovery first? I would start with **TV shows**. They supplied 86 of the 135 extra titles recorded through 25 September 2021 compared with the same period in 2020. A pilot can test whether viewers can find those titles. Licensing decisions need separate evidence on viewing and costs.

![Comparable additions by format](docs/comparison.png)

[Offline dashboard](Dashboard.html) · [Decision brief](docs/Decision-brief.pdf) · [Excel analysis](docs/Portfolio.xlsx) · [Presentation](docs/Strategy.pptx) · [Business requirements](docs/requirements.md)

Download the repository ZIP, extract it and open **Dashboard.html** in a browser. Filter by country, format, genre or addition year. Search for a title to see its five closest plot descriptions. No login, server or API key is needed.

## Three decisions from the data

| Decision | Evidence | Next step |
|---|---|---|
| Compare equivalent periods | Using all of 2020 against partial 2021 suggests a 20.3% decline. Matching dates gives **9.9% growth**. | Keep a shared cutoff in management reporting. |
| Separate participation from allocation | The US appears on 3,690 titles including 871 collaborations. Equal splitting gives **3,187.86 title equivalents**. | Use participation for partner reach and fractional weights for portfolio composition. Investigate 831 missing countries. |
| Pilot assisted discovery | Synopsis retrieval shares at least one genre on **43.4%** of suggested pairs versus **24.0%** for random suggestions. | Validate relevance with editors before testing viewer outcomes. |

## Technical evidence

- **Analytics** · [Python pipeline](build.py) and [SQL views](sql/portfolio.sql) preserve 8,807 titles, repair three misplaced durations and validate four many-to-many bridges. [Quality audit](results/quality.csv) · [Regional genre rankings](results/leading_genres.csv) · [Power BI build kit](bi/)
- **Business analysis** · [Requirements and acceptance checks](docs/requirements.md) connect a historical review to named decision owners, alternative actions and a proposed controlled pilot.
- **Data science** · [Discovery](discovery.py) evaluates 44,035 suggestions and compares four clustering solutions. [Documentary screening](classification.py) reaches **0.873 average precision** versus a **0.092 baseline** on 1,282 held-out movie additions from 2020. [Evaluation](results/classification.csv) · [Editorial queue](results/editorial_review.csv)
- **Limitations** · Catalogue metadata describes supply. There are no audience scores, viewing histories, costs or removals in the extract. A maturity code is age guidance. [Methods, statistical test and field definitions](docs/methods.md)

## Reproduce locally

Run from the repository root with Python 3.12 in a fresh virtual environment. Use an English date locale for the source month names.

~~~sh
python -m pip install -r requirements.txt
python build.py
python classification.py
python reports.py
python -m unittest discover -s tests
~~~

The build generates a local SQLite database, reporting CSVs and a standalone dashboard. Run **node tests/dashboard.js** for an additional interaction test with a lightweight DOM stub. Chart headlines and management commentary are authored for this pinned snapshot. Reassess them before changing the source.

Optional MySQL 8 deployment uses a fresh schema. Run [mysql.sql](sql/mysql.sql), install mysql-connector-python and execute **python mysql_load.py**. Select netflix_portfolio, then run [portfolio.sql](sql/portfolio.sql). SQLite is the tested reference engine.

**Source** · [Shivam Bansal, Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) · September 2021 snapshot. This independent portfolio project has no affiliation with Netflix.
