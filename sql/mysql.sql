-- Optional MySQL 8 deployment in a fresh, dedicated schema.
CREATE DATABASE netflix_portfolio CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE netflix_portfolio;
CREATE TABLE titles (
 show_id VARCHAR(12) PRIMARY KEY, title TEXT, kind VARCHAR(10), release_year INT,
 added_on DATE, added_year INT, year_gap INT, maturity VARCHAR(20),
 minutes INT, seasons INT, segment INT, INDEX by_year(added_year,kind)
);
CREATE TABLE countries (
 show_id VARCHAR(12), label VARCHAR(255), weight DOUBLE, PRIMARY KEY(show_id,label),
 INDEX by_label(label)
);
CREATE TABLE genres LIKE countries;
CREATE TABLE actors LIKE countries;
CREATE TABLE directors LIKE countries;
DELIMITER $$
CREATE PROCEDURE year_mix(IN chosen_year INT)
BEGIN
 SELECT kind, COUNT(*) AS titles_added FROM titles WHERE added_year=chosen_year GROUP BY kind;
END$$
DELIMITER ;
