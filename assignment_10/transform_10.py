import requests
import os
from dotenv import load_dotenv
from supabase import create_client
from pathlib import Path
from weather_model import WeatherClassifier
from openai import OpenAI
from prefect import task, flow

# Assignment 10 Video Link - https://www.youtube.com/watch?v=HsxxcvqB_Yw

# -=-=- Step 1: Incremental Read -=-=-
load_dotenv()

def get_supabase_client():

    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Could not get Supabase .env key(s)")

    return create_client(SUPABASE_URL, SUPABASE_KEY)

def get_openai_client():

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    

    if not OPENAI_API_KEY:
        raise ValueError("Could not get OpenAI .env key")

    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_weather_classifier():
    # Get weather_model path
    assignment_10_dir = Path(__file__).resolve().parent
    models_folder = assignment_10_dir / "models"
    weather_model = models_folder / "weather_classifier.pkl"

    return WeatherClassifier(weather_model) # Create weather_model


print("-=-=- Creating Clients -=-=-")
supabase_client = get_supabase_client()
openai_client = get_openai_client()
classifier = get_weather_classifier()
print("Clients successfully created.\n")

# Get the raw weather data from table
@task
def read_new_records():
    print("-=-=- Incremental Processing -=-=-")
    print("Getting all data from weather_raw.\n")
    response = supabase_client.table("weather_raw").select("*").order("date").execute()
    raw_data = response.data
    print("Length of the feteched data:", len(raw_data))
    print()

    # Get the enriched table dates
    enriched_response = supabase_client.table("weather_enriched").select("date").execute()

    # Incremental Processing | Only dates not in weather_enriched
    already_done = {row["date"] for row in enriched_response.data}
    to_classify = [row for row in raw_data if row["date"] not in already_done]
    print(f"Records to classify: {len(to_classify)} (skipping {len(already_done)} already enriched)\n")
    return to_classify





# -=-=- Step 2: ML Transform -=-=-
@task
def classify(records):

    print("-=-=- Creating Predictions -=-=-")
    predictions = classifier.predict(records) # Make predictions

    good = sum(1 for p in predictions if p.label == "good") # Add 1 for each good prediction
    confidences = [p.probability for p in predictions]
    print(f"Good days predicted: {good} / {len(predictions)}")
    try:
        print(f"Confidence Range: {min(confidences):.2f} – {max(confidences):.2f}")
    except ValueError as e:
        print(f"No values to create a Confidence Range.")
    print()

    enrichment_records = []
    for row, prediction in zip(records, predictions):
        enrichment_records.append({
            "date":             row["date"],
            "good_for_running": prediction.label == "good",
            "confidence":       float(round(prediction.probability, 4)),
        })
    if len(records) != 0:
        print("Sample enrichment records:")
        for r in enrichment_records[:3]:
            print(r)
        print()

        good_days = [r for r in enrichment_records if r["good_for_running"]]
        skip_days = [r for r in enrichment_records if not r["good_for_running"]]

        print(f"Good days: {len(good_days)} ({len(good_days)/len(enrichment_records):.0%})")
        print(f"Skip days: {len(skip_days)}")

        # Show a few high-confidence and borderline predictions
        enrichment_records.sort(key=lambda r: r["confidence"], reverse=False)
        print("Highest confidence (good for running):")
        for r in enrichment_records[:3]:
            print(f"  {r['date']}: {r['confidence']:.3f}")

        enrichment_records.sort(key=lambda r: abs(r["confidence"] - 0.5))
        print("Most borderline (closest to 0.5 confidence):")
        for r in enrichment_records[:3]:
            print(f"  {r['date']}: {r['confidence']:.3f}")
        print()

        return enrichment_records





# -=-=- Step 3: LLM Transform -=-=-
def make_user_message(row, good_for_running, confidence):
    prediction_text = "good for running" if good_for_running else "not ideal for running"
    return (
        f"Date: {row['date']}\n"
        f"High: {row['temperature_2m_max']}°C, Low: {row['temperature_2m_min']}°C\n"
        f"Precipitation: {row['precipitation_sum']} mm\n"
        f"Max wind speed: {row['wind_speed_10m_max']} km/h\n"
        f"Model prediction: {prediction_text} (confidence: {confidence:.0%})"
    )

@task
def enrich(enrichment_records, raw_records):
    SYSTEM_PROMPT = (
        "You are writing a one-sentence running recommendation for a daily weather summary app. "
        "You will receive weather conditions for a single day and a machine learning prediction "
        "about whether the day is good for running. "
        "Write exactly one sentence — direct, practical, and specific to the conditions. "
        "Do not use bullet points, headers, or phrases like 'Based on the data'."
    )

    print("-=-=- Making LLM Summaries -=-=-")
    if len(enrichment_records) != 0:
        for i, record in enumerate(enrichment_records):

            raw_row = raw_records[i]

            try:
                response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": make_user_message(raw_row, record["good_for_running"], record["confidence"])}
                    ],
                    max_tokens=100
                )
                summary = response.choices[0].message.content.strip()
                record["llm_summary"] = summary or "Recommendation unavailable."

            except Exception as e:
                print(f"API error on {record['date']}: {e}")
                record["llm_summary"] = "Recommendation unavailable."

            if i % 50 == 0:
                print(f"Processed {i} of {len(enrichment_records)}")
    else:
        print("No records to summarize")
    print()

    return enrichment_records





# -=-=- Step 4: Load -=-=-
@task
def load(enrichment_records):
    print("-=-=- Upserting Records to weather_enriched Table -=-=-")
    response = supabase_client.table("weather_enriched").upsert(enrichment_records, on_conflict="date").execute()
    print(f"Upserted {len(response.data)} rows into weather_enriched\n")
    return len(response.data)





# -=-=- Step 5: Verify -=-=-
@task
def verify():
    print("-=-=- Verifying Data -=-=-")
    response = supabase_client.table("weather_enriched").select("*").order("date").execute()
    print("Length of the weather_enriched table:", len(response.data))

    print("5 Exmaple Records:")
    for item in response.data[:5]:
        print(item)
    print()


    response = supabase_client.table("weather_enriched").select("*").eq("good_for_running", True).execute()
    print("Number of Days Classified as Good For Running:", len(response.data))
    # The LLM summaries seem to accurately reflect the data and model predictions. A good compares and references clear and warm
    # temperatures while a weak one mentions a "high temperature and no precipitation, it's best to avoid running..."" 

@flow(log_prints=True)
def pipeline_flow():
    records = read_new_records()
    if not records:
        print("Nothing to do - all records already enriched.")
        return

    print(f"Processing {len(records)} new records.")
    enrichment_records = classify(records)
    enrichment_records = enrich(enrichment_records, records)
    count = load(enrichment_records)
    print(f"Loaded {count} enriched records")
    verify()

if __name__ == "__main__":
    pipeline_flow()

"""
Q:  Your ML classifier was trained on one particular city's data (whichever city you chose in Week 3). If you loaded weather 
    for a different city in Week 9 that the one your model was trained on, do you expect the classifier's predictions to be 
    accurate? Why or why not?

A:  The classifier's predictions would be completely innaccurate. Each city has different weather conditions, temperatures,
    an "normal" days. One city could be always extremely hot and not viable to run in, despite it being a "perfect" day in
    that area.

    
Q:  The LLM recommendations are generated from the model's prediction and the weather features. Does the LLM have any 
    ability to "override" the classifier, or is it purely additive? What are the implications of that?

A:  The LLM does not have the ability to override the classifier. Instead, it only adds a single piece of summary data
    to the record. It's classification in the table would not change. Therefore, the LLM could say it's a good day to run
    but it would be entirely incorrect according to the classification data.


Q:  If you ran this pipeline on 50,000 records instead of 365, what would be your main concern: cost, latency, or something 
    else? How would you address it?

A:  The 2 main concerns would be cost and latency as it would take significantly longer and be much more expensive to run
    as there are more than 100x the amount of records to complete. To solve the latency issue, you could split the record
    sets into smaller subsets and make multiple API calls simultaneously instead of in series. To solve the ecost issue,
    you could either find a cheaper model or run a local model instead. 
"""