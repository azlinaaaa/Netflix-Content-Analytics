# Methods and data dictionary

**Source** [Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) by Shivam Bansal. The supplied archive identifies the data as CC0. The raw CSV is preserved byte-for-byte with its SHA-256 pinned in build.py. Latest observed addition is 25 September 2021. Historical counts may reflect survival in the snapshot and incomplete coverage.

| Table or field | Definition and handling |
|---|---|
| titles.show_id | One key per source record. The title string can repeat. Unknown is a real movie name. |
| title, kind, maturity | Display title, Movie or TV Show and audience age classification. Seven classifications remain absent after repair. |
| added_on, added_year | Parsed ISO date and calendar year. Exclude undated rows only from time series. |
| release_year, year_gap | Source year and addition year minus release year. Retain negative gaps for investigation. A TV show's recorded year can describe a later season. |
| minutes, seasons | Separate integer units. Move minutes from maturity only for movies with empty duration and an exact numeric minute pattern. |
| countries, genres, actors, directors | One distinct trimmed label per title per bridge. Empty tokens are excluded. Names are credited strings and may conflate people. |
| weight | Reciprocal of distinct labels on that title within the bridge. Only titles with a known label enter the denominator. |
| segment | Exploratory genre cluster. IDs have no ordinal interpretation. |
| description | Source synopsis used for retrieval and classification. |
| annual, monthly, comparable | Title counts by addition date. Suppress 2021 full-year change. Monthly window covers consecutive months January 2015 to August 2021. Comparable uses January 1 to September 25 inclusive. |

## Analytical checks

The 2019 to 2020 movie count fell by 140 while shows increased by three. A descriptive Pearson independence test of format by year gives chi-square 2.43, p = 0.119 and Cramer's V = 0.025. This small association does not identify the cause of the volume change. The snapshot is not a random sample and related franchises may violate independence.

**Retrieval.** L2-normalised synopsis TF-IDF, English stop words, minimum document frequency two, log term frequency and exact blockwise cosine search. Ties use source order. For every seed, compare five alternatives against five random titles sampled without replacement excluding the seed, RNG seed 42. Score the fraction sharing any genre, averaged over seeds. Genres never enter the search vector. Broad genre tags inflate agreement. Coverage counts distinct suggested IDs divided by 8,807. No user preferences were observed.

**Clustering.** Fit K-means to normalised multi-hot genre vectors at k = 4, 6, 8 and 10. Choose the strongest silhouette on a fixed 2,000-row sample. The ten-cluster fit scores 0.307 but stability across two seeds is weaker than at eight clusters (adjusted Rand index 0.670 vs 0.814). Treat these as exploratory groups. Revisit eight clusters before using fixed editorial categories.

**Tag screening.** Fit vocabulary on pre-2020 movie additions only. Test on 2020 movie additions after excluding identical training descriptions. Compare class-weighted logistic regression with the training prevalence baseline. Average precision measures ranking quality. Precision, recall and F1 use a fixed 0.5 cutoff. Scores are uncalibrated. Titles in the review queue may be correctly labelled. Human review is required. No automatic writes occur.
