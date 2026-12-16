import requests
import os
from dotenv import load_dotenv
from supabase import create_client
from pathlib import Path
from weather_model import WeatherClassifier
from openai import OpenAI
from prefect import task, flow

# Assignment 11 Video Link - hhttps://youtu.be/yUH0C-qZVds

# -=-=- Step 0: Base Setup -=-=-
load_dotenv()

# .env variables
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# File Structure
assignment_10_dir = Path(__file__).resolve().parent
models_folder = assignment_10_dir / "models"
weather_model = models_folder / "weather_classifier.pkl"

supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
openai_client = OpenAI(api_key=OPENAI_API_KEY)
classifier = WeatherClassifier(weather_model)

SYSTEM_PROMPT = (
    "You are writing a one-sentence running recommendation for a daily weather summary app. "
    "You will receive weather conditions for a single day and a machine learning prediction "
    "about whether the day is good for running. "
    "Write exactly one sentence — direct, practical, and specific to the conditions. "
    "Do not use bullet points, headers, or phrases like 'Based on the data'."
)





# -=-=- Step 1: Extract -=-=-
@task(retries=2, retry_delay_seconds=10)
def extract() -> list: 

    # Access the API and get the data for 2023 in Orlando, Florida
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": 28.54,
        "longitude": -81.38,
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
        ],
        "timezone": "America/New_York",
    }

    # wait and process response
    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()["daily"]

    # Checks if there are 365 days of data in each column
    for column in data:
        if len(data[column]) != 365:
            raise ValueError(f"Error: \"{column}\" does not have a full year's worth of data")

    # convert from columnar to into row of dicts
    records = [] # empty records list
    # for length of dates
    for i in range(len(data["time"])):
        record = {
            "date": data["time"][i], 
            "temperature_2m_max": data["temperature_2m_max"][i], 
            "temperature_2m_min": data["temperature_2m_min"][i], 
            "precipitation_sum": data["precipitation_sum"][i], 
            "wind_speed_10m_max": data["wind_speed_10m_max"][i]
            }

        records.append(record) # add to end of record list

    print("Extract Step Completed.")
    print(f"Length of Records:", len(records))
    return records





# -=-=- Step 2: Load Raw Data -=-=-
@task(retries=2, retry_delay_seconds=5)
def load_raw(records: list) -> None:
    response = supabase_client.table("weather_raw").upsert(records, on_conflict="date").execute()
    print("Load Raw Data Step Completed")
    print(f"Upserted {len(response.data)} rows into the weather_raw table.")





# -=-=- Step 3: Transform Task -=-=-
@task
def transform(raw_records: list) -> list:

    # -=- Incremental Processing -=-
    # Get all data in weather_raw table
    response = supabase_client.table("weather_raw").select("*").order("date").execute()
    raw_data = response.data

    # Get the enriched table dates
    enriched_response = supabase_client.table("weather_enriched").select("date").execute()

    # Incremental Processing | Only dates not in weather_enriched
    already_done = {row["date"] for row in enriched_response.data}
    to_classify = [row for row in raw_data if row["date"] not in already_done]
    print(f"Records to classify: {len(to_classify)} (skipping {len(already_done)} already enriched)\n")


    # -=- ML Classification -=-
    predictions = classifier.predict(to_classify)

    good = sum(1 for p in predictions if p.label == "good") # Add 1 for each good prediction
    print(f"Good days predicted: {good} / {len(predictions)}")
    
    # Add prediction and confidence to enrichment records
    enrichment_records = []
    for row, prediction in zip(to_classify, predictions):
        enrichment_records.append({
            "date":             row["date"],
            "good_for_running": prediction.label == "good",
            "confidence":       float(round(prediction.probability, 4)),
            "llm_summary":      None,
        })


    # -=- LLM Enrichment -=-
    for i, record in enumerate(enrichment_records):

        raw_row = to_classify[i]
        prediction_text = "good for running" if record["good_for_running"] else "not ideal for running"
        user_message = (
                f"Date: {raw_row['date']}\n"
                f"High: {raw_row['temperature_2m_max']}°C, Low: {raw_row}°C\n"
                f"Precipitation: {raw_row['precipitation_sum']} mm\n"
                f"Max wind speed: {raw_row['wind_speed_10m_max']} km/h\n"
                f"Model prediction: {prediction_text} (confidence: {record["confidence"]:.0%})"
            )
        
        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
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

    
    print("Transform Step Completed.")
    print(f"Enriched {len(enrichment_records)} records.")
    return enrichment_records





# -=-=- Step 4: Load Enriched Task -=-=-
@task(retries=2, retry_delay_seconds=5)
def load_enriched(enrichment_records: list) -> None:

    if not enrichment_records:
        print("No new enrichment records to load.")
        return

    response = supabase_client.table("weather_enriched").upsert(enrichment_records, on_conflict="date").execute()
    print(f"Upserted {len(response.data)} rows into weather_enriched")





# -=-=- Step 5: Pipeline Flow -=-=-
@flow(log_prints=True)
def etl_pipeline() -> None:

    # Step 1
    raw_records  = extract()

    # Step 2
    load_raw(raw_records)

    # Step 3
    enrichment_records = transform(raw_records)

    # Step 4
    load_enriched(enrichment_records)
    print("Pipeline Complete.")


if __name__ == "__main__":
    etl_pipeline()