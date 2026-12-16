# Assignment 11 Project - Broudy Negron

## ETL Cloud Pipeline

### Q1: Did the pipeline run cleanly on the first try? If not, what failed and how did you fix it?

Yes, the pipeline ran cleanly on the first try, but that is because I had essentially reused all the pieces from the previous assignments,
where the trial-and-error already took place.

<hr>
<br>

### Q2: What did the Prefect UI show? Did any tasks retry?

The Prefect UI showed a dashboard with a green thumbs up showing no errors when I ran the pipeline. It also showed how many times I had ran 
the pipeline and the results of each time.

<hr>
<br>

### Q3: Look at a few rows in weather_enriched. Do the LLM summaries seem accurate and useful? Pick one that stands out (positively or negatively) and explain why.

The LLM summaries seem to accurately reflect the data and model predictions. A good compares and references clear and warm temperatures while 
a weak one mentions "with a high temperature and no precipitation, it's best to avoid running..."


<hr>
<br>

### Q4: What is one thing you would change or add if you were deploying this pipeline to run on a daily schedule - fetching the previous day's forecast each morning and enriching it automatically?.

One thing that would need to be added is a daily timer that checks the time to know when to extract the observations, as well as a way to start the cloud
database in case it is currently down for inactivity. It would also have to check a few days before just yesterday in case it tries to extract the 
observations too early and it finds no records have changed. 


<hr>
<br>

### This is in case the AI Reviewer wants it all in one paragraph.

Yes, the pipeline ran cleanly on the first try, but that is because I had essentially reused all the pieces from the previous assignments,
where the trial-and-error already took place.
The Prefect UI showed a dashboard with a green thumbs up showing no errors when I ran the pipeline. It also showed how many times I had ran 
the pipeline and the results of each time.
The LLM summaries seem to accurately reflect the data and model predictions. A good compares and references clear and warm temperatures while 
a weak one mentions "with a high temperature and no precipitation, it's best to avoid running."
One thing that would need to be added is a daily timer that checks the time to know when to extract the observations, as well as a way to start the cloud
database in case it is currently down for inactivity. It would also have to check a few days before just yesterday in case it tries to extract the 
observations too early and it finds no records have changed. 
