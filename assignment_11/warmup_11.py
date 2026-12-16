# -=-=- Perfect Orchestration -=-=-
# Q1
"""
Q:  What is the difference between a @task and a @flow in Prefect? You have a helper function that converts a temperature from Celsius to 
    Fahrenheit — a pure, in-memory calculation with no I/O. Would you decorate it with @task? Why or why not?

A:  A task is a stage or step in the pipeline. The flow is the full path that the pipeline takes. The helper function does not need a task 
    decorator as it would be overkill. Tasks are useful for steps that can easily fail, and a small input/output number can be handled
    with exceptions
"""

# Q2
from prefect import task

@task(retries=3, retry_delay_seconds=30)
def call_api():
    pass

# Q3
"""
Q:  You run your pipeline and the Prefect UI shows: extract is Completed, load_raw is Completed, transform is Failed, load_enriched never 
    ran. In a comment block, describe: where in the UI do you look to understand what went wrong, and what specific information would you 
    expect to find there?

A:  I would look in the Transform step of the UI since the transform is what first failed. I would look at the logs and see what ran into
    an error and why, so look for things like error messages.

"""
# -=-=- Productions Patterns -=-=-
# Q1
"""
Q:  Explain what raise_for_status() does and why it is better than writing if response.status_code != 200: print("error") in a pipeline 
    task. What happens to downstream tasks in each case when the API returns a 500 error?


A:  The raise_for_status waits for a status response and raises an exception when the status is not ok. When using the print version, it
    fails silently and continues running, causing even more errors down the road and could lead to an unclear reason for failure in the 
    pipeline. A raise_for_status() fails loudly and doesn't let the pipeline continue, allowing you to know exactly what went wrong where.
"""

# Q2
"""
Q:  What does upsert protect you from in this scenario, and what would happen if you had used plain insert instead?

A:  Upsert would protect from any duplicate key/entry errors. Plain insert would give errors as you are trying to insert data already in 
    the table, which would have conflicting primary keys and cause a failed insertion, which would fail the entire transaction.
"""

# Q3
from prefect.logging import get_run_logger

@task
def foo(enrichment_records: list):
    logger = get_run_logger()
    logger.info(f"Upserting {len(enrichment_records)} records")

# Q4
"""
Q:  Explain how the incremental processing check in the transform task contributes to idempotency. If you removed it and the pipeline ran 
    the ML and LLM steps on all 365 records every time, what would be the practical consequences (in terms of cost, time, and data 
    correctness)?

A:  Idempotency is when a program has the same outcome running once as it would running multiple times. Incremental processing skips already
    processed data, so it wouldn't redo data that is already enriched. If you removed it from the pipeline, it would increase the cost and
    time as you are now doing all 365 records every single time, and data correctness would stay the same except for LLM summaries, as it
    gives it more chances to hallucinate as you are calling more writes. 
"""