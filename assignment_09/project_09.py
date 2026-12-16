import requests
import os
from dotenv import load_dotenv
from supabase import create_client

# Assignment 9 Video Link - https://youtu.be/eLuJSxqG7NI

# -=-=- Step 1: Extract -=-=-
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

# Small Summary
print("-=-=- Small Summary -=-=-")
for column in data:
    print(f"Column Title: {column} - number of items: {len(data[column])}")

    # Checks if there are 365 days of data in each column
    if len(data[column]) != 365:
        raise ValueError(f"Error: \"{column}\" does not have a full year's worth of data")
print()




# -=-=- Step 2: Transform -=-=-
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
print("-=-=- Records List Info -=-=-")
print(records[0])
print(records[-1])
print()
print("Length of Records List:", len(records))
print()
# You should expect 365 records for a full year, one for each day and it not being a leap year.
# The list has 365 entries





# -=-=- Step 3: Load -=-=-
def get_client():
    
    load_dotenv()

    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Could not get .env key(s)")

    return create_client(SUPABASE_URL, SUPABASE_KEY)

def safe_upsert(supabase, records):
    response = supabase.table("weather_raw").upsert(records, on_conflict="date").execute()
    print("Rows Affected: ", len(response.data))


print("-=-=- Creating Client -=-=-")
supabase_client = get_client()
print("Client successfully created.\n")

print("-=-=- Upserting Records -=-=-")
safe_upsert(supabase_client, records)
print()

print("-=-=- Upserting Records... Again -=-=-")
safe_upsert(supabase_client, records)
print()
#   Idempotency keeps the pipeline from breaking when trying to insert the records into the database.





# -=-=- Step 4: Verify -=-=-
print("-=-=- Verifying Table Data -=-=-")

response = supabase_client.table("weather_raw").select("*").order("date").execute()
print("Length of the weather_raw table:", len(response.data))

print("\nEarliest Record:")
print(response.data[:1])

print("\nLatest Record:")
print(response.data[-1])


response = supabase_client.table("weather_raw").select("*").eq("date", "2023-07-04").execute()
print("\n2023-07-04 Record:")
print(response.data)
