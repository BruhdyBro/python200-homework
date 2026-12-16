-- Q1: Raw Table Summary
SELECT count(*) AS num_rows, MAX(loaded_at) AS most_recent 
FROM weather_raw
-- num_rows: 365 | most_recent: 2026-12-15 23:03:24.556117+00

-- Q2: Enriched Table Summary
SELECT COUNT(*) AS enriched_rows, MAX(enriched_at) AS last_enriched,
  ROUND(100.0 * (SELECT COUNT(*) FROM weather_enriched WHERE good_for_running = true) / COUNT(*) , 1) AS percent_good
FROM weather_enriched;
-- num_rows: 365 | most_recent: 2026-12-15 23:03:26.932266+00 | percent_good: 18.6


/*
Q:  Look at the most recent loaded_at and enriched_at timestamps. Are they from the pipeline run you just finished? Explain why or why not.

A:  No they are not from the most recent pipeline run. The most recent pipeline run was a test for incremental processing, where there were 
    no records to be processed. As a result it did not load on the most recent run, but rather the one before where I manually deleted some
    of the records to test the full pipeline.

Q:  Is your percentage of good days for running what you expected for your city? Explain your answer in one or two sentences.

A:  No, I expected a much higher percentage as Florida is called the Sunshine state, and yet it only has 18% for good days. This might be 
    due to the original values trained that defined what a good day was, and the criteria made it difficult for hot or rainy days to be
    considered good for running, despite it being a normal in this area.
*/