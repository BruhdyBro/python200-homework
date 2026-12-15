-- Q1: Dates with no Enrichment
SELECT r.date
FROM weather_raw r
LEFT JOIN weather_enriched e 
  ON r.date = e.date
WHERE e.date IS NULL
ORDER BY r.date;
-- Before: 365 | After: 0



-- Q2: Good vs. Not Good
SELECT good_for_running, COUNT(*) as num_days 
FROM weather_enriched
GROUP BY good_for_running;
-- False: 297 | True: 68
/*
Q:  How did the result of Query 1 change between the two runs? what does that tell you about the incremental porocessing in Step 1?

A:  The results changed by the full 365 days, as there were no enriched dates. Running the program a second time upserts 0 records 
    and makes 0 API calls. Therefore, the incremental processing saves a significant amount of time and resources.

Q:  Does the result of Query 2 match the good-day count your python code printed in Step 5?

A:  Yes, both returned 68 good days classified as good_for_running.
*/