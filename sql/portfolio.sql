CREATE VIEW annual AS
WITH totals AS (
 SELECT added_year, COUNT(*) AS additions,
        SUM(CASE WHEN kind='Movie' THEN 1 ELSE 0 END) AS movies
 FROM titles WHERE added_year IS NOT NULL GROUP BY added_year
), comparison AS (
 SELECT *, LAG(additions) OVER (ORDER BY added_year) AS prior_total
 FROM totals
)
SELECT added_year, additions, movies, additions-movies AS series,
       CASE WHEN added_year < 2021 THEN ROUND(100.0*(additions-prior_total)/prior_total,2) END AS yoy_pct,
       CASE WHEN added_year=2021 THEN 'Through Sep 25' ELSE 'Calendar year' END AS period_scope
FROM comparison;

CREATE VIEW geography AS
SELECT label AS country, COUNT(*) AS participations,
       ROUND(SUM(weight),4) AS allocated_titles,
       SUM(CASE WHEN weight<1 THEN 1 ELSE 0 END) AS collaborations
FROM countries GROUP BY label;

CREATE VIEW leading_genres AS
WITH counts AS (
 SELECT c.label AS country, g.label AS genre, COUNT(*) AS titles_count
 FROM countries c JOIN genres g ON c.show_id=g.show_id
 GROUP BY c.label,g.label
), ranked AS (
 SELECT *, DENSE_RANK() OVER(PARTITION BY country ORDER BY titles_count DESC) AS position_no
 FROM counts
)
SELECT * FROM ranked WHERE position_no<=3;

CREATE VIEW comparable AS
SELECT added_year, kind, COUNT(*) AS additions
FROM titles WHERE added_year BETWEEN 2019 AND 2021 AND SUBSTR(added_on,6,5)<='09-25'
GROUP BY added_year,kind;

CREATE VIEW monthly AS
WITH periods AS (
 SELECT SUBSTR(added_on,1,7) AS month_id, COUNT(*) AS additions
 FROM titles WHERE added_on BETWEEN '2015-01-01' AND '2021-08-31'
 GROUP BY SUBSTR(added_on,1,7)
)
SELECT month_id, additions,
 CASE WHEN COUNT(*) OVER w=12 THEN SUM(additions) OVER w END AS trailing_year
FROM periods WINDOW w AS (ORDER BY month_id ROWS BETWEEN 11 PRECEDING AND CURRENT ROW);
