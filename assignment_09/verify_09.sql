-- Row Count and Date Range
SELECT COUNT(*) AS num_row, MIN(date) AS min_date, MAX(date) AS max_date FROM weather_raw;

-- Missing Values
SELECT COUNT(*) AS null_weather_rows
FROM weather_raw
WHERE temperature_2m_max IS NULL
   OR temperature_2m_min IS NULL
   OR precipitation_sum IS NULL
   OR wind_speed_10m_max IS NULL;

/*
Q:  Do your SQL results match your Python results from Step 4?

A:  Yes, it returns a total of 365 rows, the earliest date as '2023-01-01', and the latest date as '2023-12-31'

Q:  Is the row count exactly what you expected for one year of daily data? Is the latest date what you expected? If either one is 
    different, explain why. Look back at every place in this assignment where you wrote rows to weather_raw.

A:  Yes, the row count is correct for a full year worth of data that is not on a leap year. The only thing that wasn't expected
    was having the Python script return '2023-11-15' as the latest date because the data was not sorted by the primary key like it
    is default on Supabase. This was fixed by sorting by date.
*/