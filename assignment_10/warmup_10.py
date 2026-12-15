# -=-=- ML vs. LLM in Pipelines -=-=-
# Q1
"""
Q:  Explain the difference between what the ML classifier produces and what the LLM produces in this week's pipeline. 
    Why does each tool do what it does? What would go wrong if you tried to swap them - using the LLM to make the 
    binary good/skip prediction and the ML model to write the recommendation?

A:  An ML creates a deterministic output based on numerical data, while an LLM creates a readable language output. 
    The ML makes predictions from the input of numerical or categorical information and returns a probability or
    binary label. The LLM makes a human-like text response based of semantic meaning text. If you tried to swap them,
    it wouldn't work because the ML cannot produce a dynamic text response and the LLM could hallucinate numbers
    that need to be specific and is much more expensive annd slower.
"""

# Q2
"""
1. Converting a date string like "2023-07-04" to day-of-week.
A: Deterministic Code - Datetime package.

2. Classifying a job posting as "entry-level", "mid-level", or "senior" based on freeform text.
A: LLM - Analyze text and determine level.

3. Predicting customer churn given 15 numeric features and a labeled training dataset.
A: ML - Making predictions based of numerical data.

4. Normalizing inconsistent city names ("NYC", "New York City", "New York, NY") to a canonical form.
A: Deterministic Code - Simple replace function (only if name variations are known).

5. Summing a column of revenue figures.
A: Deterministic Code - Simple sum function.
"""

# Q3
"""
Q:  What is the incremental processing, and why is it important for this pipeline? What would happen - in terms of 
    cost and data correctness - if the transform script re-processed all 365 records everytime it ran?

A:  Incremental Processing is only classifying data that has not yet been classified. It is important because it 
    ensures that only data that is new is processed instead of repeating the data it has already done. Without it,
    costs could skyrocket as your doing extra data unnecessarily, as well as wasting a significant amount of time.
"""





# -=-=- Prompt Design -=-=-
# Q1
"""
    "You are writing a two-sentence running recommendation for a daily weather summary app. "
    "You will receive weather conditions for a single day and a machine learning prediction "
    "about whether the day is good for running. "
    "Write exactly two sentences — direct, practical, and specific to the conditions. "
    "The first will state the prediction result. The second will explain the reasoning. "
    "Do not use bullet points, headers, or phrases like 'Based on the data'."

    To accommodate two sentences, the one-sentence check (split from ".") needs to be adjusted to allow 2 sentences.
"""

from openai import OpenAI
import time
# Q2
def call_with_retry(client, messages, max_retries=3):
    for tries in range(max_retries):
        try:
            return client.chat.completions.create(model="gpt-4o-mini", messages=messages)

        except Exception as e:
            print("Error: failed on try", tries + 1)
            print(e)
            time.sleep(2)

    return None

# This would be used if there is a problem calling the LLM and getting a response, so it could retry the call without the 
# pipeline crashing because it moves on without a response from the LLM.