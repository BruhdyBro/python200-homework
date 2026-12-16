# -=-=- Supabase Connection -=-=-
# Q1
"""
Q:  What are the two pieces of information supabase-py needs to connect to your project? Where do you find them in the Supabase 
    dashboard, and why should they never be hardcodecd in a Python script?

A:  Supabase uses both the Project URL and the Anon API key. The Project URL can be found on the main Project Overview page,
    underneath the project title. The API Key is found under the Project Settings -> API Keys -> View legacy API Keys. The
    reason that these should never be hardcoded in a Python Script is that, if it gets comitted to GitHub, then the key can
    be scraped by crawler bots within minutes. This would mean that your info is now public and anyone that gets access to 
    your key or URL can have the same control that you would by accessing the resources that are alotted to you.
"""

# Q2
import os
from dotenv import load_dotenv
from supabase import create_client

def get_client():
    
    load_dotenv()

    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Could not get .env key(s)")

    return create_client(SUPABASE_URL, SUPABASE_KEY)

# Q3
"""
Q:  What is Row Level Security (RLS), and why did you disable it on your tabels for this course? In what kind of real-world 
    application would you want to keep it enabled?

A:  RLS allows you to define specific access policies for each table created on the database. It was disabled because this 
    project is a small one-off with no sensitive user data that needs to be hidden from others. In real-world applications,
    this would be used to hide sensitive user information where you should only see yours.
"""





# -=-=- Supabase-py CRUD -=-=-
# Q1
from datetime import date, timedelta

def insert_test_record(supabase):
    record = {
        "date": date.today().isoformat(),
        "temperature_2m_max": 30,
        "temperature_2m_min": 24,
        "precipitation_sum": 0,
        "wind_speed_10m_max": 25
    }

    response = supabase.table("weather_raw").insert(record).execute()
    print(response)

supabase_client = get_client()
insert_test_record(supabase_client)
print()

"""
Q:  What would happen if you ran the function twice? How would you change the call to make it safe to run multiple times?

A:  Running the function twice would return an error because the date is used as the primary key, meaning only one piece of 
    weather data can be used each day. To make it safe to run multiple times, you'd have to use upsert instead of insert.
    This causes the record to update if the key already exists on a conflict.
"""

# Q2
def get_records_by_date_range(supabase, start, end):
    response = supabase.table("weather_raw").select("*").gte("date", start).lte("date", end).execute()

    return response.data

# Get 1 week before/after today
today = date.today()
next_week = today + timedelta(weeks=1)
last_week = today - timedelta(weeks=1)

date_range = get_records_by_date_range(supabase_client, last_week.isoformat(), next_week.isoformat())
for day in date_range:
    print(day)
print()

# Q3
"""
Q:  Explain the difference between insert and upsert in a supabase-py. Give a concrete example of when you would choose each.

A:  Insert simply adds an item to a table if it does not exsit. Upsert adds an item to a table if it does not exist, and updates
    the entry if the item does already exist. You would use insert on any transaction that will always create a new item, for
    example, a purchase going through on your credit card. You would use upsert when there is a possibility that the table might
    already exist, for exxample, adding a weather observation where the weather can be unpredictable.
"""

def safe_upsert(supabase, records):
    response = supabase.table("weather_raw").upsert(records, on_conflict="date").execute()
    print("Rows Affected: ", len(response.data))

record_list = [
    {"date": "2026-12-12", "temperature_2m_max": 30, "temperature_2m_min": 24, "precipitation_sum": 0, "wind_speed_10m_max": 25},
    {"date": "2026-12-13", "temperature_2m_max": 25, "temperature_2m_min": 13, "precipitation_sum": 5, "wind_speed_10m_max": 15},
    {"date": "2026-12-14", "temperature_2m_max": 20, "temperature_2m_min": 10, "precipitation_sum": 10, "wind_speed_10m_max": 12},
    {"date": "2026-12-15", "temperature_2m_max": 35, "temperature_2m_min": 30, "precipitation_sum": 8, "wind_speed_10m_max": 35},
]

safe_upsert(supabase_client, record_list)
print()





# -=-=- Idempotency -=-=-
# Q1
"""
Q:  Explain why idempotency matters for a data pipeline. Give one concrete example of what goes wrong in a non-idempotent pipeline 
    when the script crashes halfway through and is restarted.

A:  Idempotency matters in a data pipeline because sometimes pipelines retry in case of an error. As a result, it might need to 
    re-input information that it did before, which could lead to duplicate entries or errors. One example is if a script crashes
    and has to restart halfway through, then half of the records would either be readded, giving duplicate data and needing the
    table to be cleaned from the duplicate data, or giving an error each time the data tries to add information that was already
    in the table, causing another crash.
"""