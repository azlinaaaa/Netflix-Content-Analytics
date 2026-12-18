# Power BI Desktop build kit

Create a text parameter ResultsFolder pointing to the results directory. Paste Titles.pq into a blank query named Titles. Import countries.csv and genres.csv as Countries and Genres. Use UTF-8, text IDs and decimal weights with a dot decimal separator. Relate Titles[show_id] one-to-many to each bridge, filtering from Titles to the bridges. Create each measure separately from Measures.dax.

1. Portfolio page. Use titles count, movie share and dated titles as cards. Put added_year on the horizontal axis and Comparable Additions by kind on a stacked column chart. Exclude missing years. Label the chart January 1 through September 25. Check 2020 at 1,363 and 2021 at 1,498.
2. Geography page. Rank Countries[label] by Participating Titles, display Allocated Titles beside it and slice by Titles[kind]. US totals should read 3,690 and 3,187.86. Keep country selection local to the bridge measures.
3. Quality page. Import quality.csv and compare missing_before and missing_after. Label these snapshot totals and disable title slicer interactions.

The offline dashboard is ready to use. This separate kit requires assembly and validation in Desktop.
