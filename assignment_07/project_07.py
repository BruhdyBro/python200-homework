from smolagents import CodeAgent, OpenAIServerModel, tool
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
from dotenv import load_dotenv
import os

# -=-=- Pre-Task -=-=-
if load_dotenv():
    print('Successfully loaded environment variables from .env')
else:
    print('Warning: could not load environment variables from .env')

api_key = os.getenv("OPENAI_API_KEY")
model_to_use = "gpt-4o-mini"  # default model ID
model = OpenAIServerModel(
    api_key=api_key,
    model_id=model_to_use,
)

OUTPUTS_DIR = Path("outputs")
RESOURCES_DIR = Path("resources")
HAPPINESS_DIR = RESOURCES_DIR / "happiness_project"





# -=-=- Task 1 -=-=-
df = None
COLUMN_NAMES = {
    "Country": "country",
    "Regional indicator": "region",
    "Happiness score": "happiness_score",
    "Ladder score": "happiness_score",   # the 2024 file uses this name
    "GDP per capita": "gdp_per_capita",
}

@tool
def load_happiness_data() -> dict:
    """
    Loads the world_happiness csv files into the df variable. 

    Returns:
        Dictionary metadata with the df shape and column names. Access with bracket notation (result["shape"]).
    
    """

    global df

    frames = []
    for path in sorted(HAPPINESS_DIR.glob("world_happiness_*.csv")):
        year_df = pd.read_csv(path, sep=";", decimal=",")
        year_df = year_df.rename(columns=COLUMN_NAMES)
        year_df["year"] = int(path.stem.split("_")[-1])   # "world_happiness_2020" -> 2020
        frames.append(year_df)

    df = pd.concat(frames, ignore_index=True)

    return {"shape": df.shape, "columns": df.columns.tolist()}

@tool
def summarize_column(column: str) -> dict:
    """Return descriptive statistics for a single column in the loaded dataset.
    
    Args:
        column: name of the column to summarize.

    Returns:
        a dict of a cleaned version of a column.describe.to_dict() or a dict of an error and message.
    """

    if df is None:
        return {"error": "Please load the dataset using load_happiness_data first."}

    if column not in df.columns:
        return {"error": f"{column} is not a column. Available options: {df.columns.tolist()}"}

    return df[column].describe().to_dict()

@tool
def compute_correlation(col1: str, col2: str) -> dict:
    """Compute the Pearson correlation coefficient and p-value between two numeric columns.
    
    Args:
        col1: First column name to compute.
        col2: Second column name to compute.
        
    Returns:
        A dict showing col1, col2, pearson correlation coefficient, and the p-value, or an error dict.
    """
    
    if df is None:
        return {"error": "Please load the dataset using load_happiness_data first."}
    
    if col1 not in df.columns:
        return {"error": f"'{col1}' is not a column. Available options: {df.columns.tolist()}"}
    if col2 not in df.columns:
        return {"error": f"'{col2}' is not a column. Available options: {df.columns.tolist()}"}
    
            
    result = pearsonr(df[col1], df[col2])
    return {"col1": col1, "col2": col2, "pearson_r":round(float(result.statistic), 4), "p_value": round(float(result.pvalue), 4)}

@tool
def get_top_n_countries(column: str, year: int, n: int = 5) -> dict:
    """Return the top N countries ranked by a given column for a specific year.
    
    Args:
        column: Name of the column.
        year: Specific year to get data from.
        n: How many data points to get.

    Returns:
        A dict containing each country name and the value from that column, or an error dict.
    """
    
    if df is None:
        return {"error": "Please load the dataset using load_happiness_data first."}

    if column not in df.columns:
        return {"error": f"'{column}' is not a column. Options: {df.columns.tolist()}"}

    if n <= 0:
        return {"error": f"'{n}' is not valid. Please choose n > 0"}

    valid_years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
    if year not in valid_years:
        return {"error": f"'{year}' is not a valid year in the data. Available options: {valid_years}"}

    filtered_df = df[df["year"] == year]
    sorted_df = filtered_df.sort_values(by=column, ascending=False)

    answer = []
    answer = []

    for _, row in sorted_df.head(n).iterrows():
        answer.append({"country": row["country"], column: row[column]})

    return answer

@tool
def get_df() -> pd.DataFrame:
    """
    gets the global df variable

    Returns:
        Pandas dataframe of the World Happiness data.
    """

    if df is None:
        temp = load_happiness_data()
    
    return df





# -=-=- Task 2 -=-=-
model = OpenAIServerModel(api_key=api_key, model_id="gpt-4o-mini")

SYSTEM_PROMPT = """
You are a data analyst assistant for the World Happiness dataset.
Use the available tools for loading data, summarizing columns, computing correlations,
and ranking countries. The get_df tool will give you access to the raw Dataframe. 
Write Python code directly only when the tools are not sufficient
(for example, when creating custom plots or computing something the tools don't cover).
Be concise and student-friendly in your responses

When accessing dictionary values, ALWAYS use bracket notation:
result["key"].
"""

agent = CodeAgent(
    tools=[load_happiness_data, summarize_column, compute_correlation, get_top_n_countries, get_df],
    model=model,
    instructions=SYSTEM_PROMPT,
    additional_authorized_imports=["pandas", "matplotlib.pyplot", "scipy.stats"],
    max_steps=8,
)




if __name__ == "__main__":
    # -=-=- Task 3 -=-=-
    queries = [
        "Load the happiness data and tell me its shape and column names.",
        "Summarize the happiness_score column.",
        "What is the correlation between gdp_per_capita and happiness_score? Is it statistically significant?",
        "Show me the top 5 happiest countries in 2020.",
        "Plot happiness_score over the years as a line chart, with one line per region. Save the plot to outputs/happiness_by_region.png.",
    ]

    for query in queries:
        print(f"\n--- Query: {query} ---")
        response = agent.run(query, reset=False,)
        print(response)
        print("\n" + "-="*20 + "-\n")





    # -=-=- Task 4 -=-=-
    # My query 1
    my_query_1 = "Summarize the gdp_per_capita column"   
    response_1 = agent.run(my_query_1, reset=False)
    print(response_1)
    # This triggered the summarize_column tool and returned all the information that df_column.describe().to_dict() would have

    print("\n" + "-="*20 + "-\n")

    # My query 2
    my_query_2 = "plot a line chart for the Perceptions of corruption over the year for Denmark. Save the plot to outputs/corruption_denmark.png"   
    response_2 = agent.run(my_query_2, reset=False)
    print(response_2)
    # This triggered both tools and code generation, as it loads the df and then has to generate code to create (and save) the line chart.





# -=-=- Task 5 -=-=-
"""
1.  The tool returned 3 values for the correlation in the form of a dictionary. It returned the pearson_r value, the p_value, and finally,
it returned a boolean for significant. In this case, significant was true which means that the correlation is significant/strong. It did 
not describe the direction but it can be assumed from the sign of the correlation coefficient.

2. I was surprised that the agent had a difficult time understanding the load_happiness_data tool. It constantly struggled thinking that
it would return a dataframe (despite being told it doesn't) or that it couldn't figure out how to access the returned values even though 
it was explicitly described in the System Prompt and the docstring. It would constantly try to use dot notation which wouldn't work.

3. One tool that would make this more useful, would be a tool to give the agent access to the DF data directly. The agent ends up jumping
through hurdles trying to find and access the data, so giving it access to see the raw data can help it make code generation much simpler.
I ended up implementing this.
"""