import pandas as pd
from serpapi import GoogleSearch
import re
from sklearn.preprocessing import OneHotEncoder

descriptions = { "event_id": "TixInfo event id",
    "promoter": "Event (promoter) name as the marketplace listed it",
    "act": "Main artist, comedian or show",
    "category": "Music, Sports, Comedy or Theater",
    "event_date": "Local date of the event",
    "event_month": "Month of the event", # added
    "venue": "Venue name",
    "venue_size": "Venue capacity",
    "city": "City of the venue",
    "state": "State of the venue", # added
    "region_northeast": "1 = in the northeast region, 0 = elsewhere", # added
    "region_south": "1 = in the south region, 0 = elsewhere", # added
    "region_west": "1 = in the west region, 0 = elsewhere", # added
    "country": "Country of the venue (ISO 3166 code)",
    "marketplace": "Partner marketplace the price came from",
    "date_recorded": "Day the price was recorded",
    "lowest_price_usd": "Cheapest ticket for that marketplace and day",
    "days_before_event": "Days between the recording and the event"}

regions = {
    "northeast": {
        "Connecticut", "Maine", "Massachusetts", "New Hampshire",
        "Rhode Island", "Vermont", "New Jersey", "New York",
        "Pennsylvania"
    },

    "midwest": {
        "Illinois", "Indiana", "Michigan", "Ohio", "Wisconsin",
        "Iowa", "Kansas", "Minnesota", "Missouri", "Nebraska",
        "North Dakota", "South Dakota"
    },

    "south": {
        "Delaware", "Florida", "Georgia", "Maryland",
        "North Carolina", "South Carolina", "Virginia",
        "District of Columbia", "West Virginia", "Alabama",
        "Kentucky", "Mississippi", "Tennessee",
        "Arkansas", "Louisiana", "Oklahoma", "Texas"
    },

    "west": {
        "Arizona", "Colorado", "Idaho", "Montana",
        "Nevada", "New Mexico", "Utah", "Wyoming",
        "Alaska", "California", "Hawaii", "Oregon",
        "Washington"
    }
}
        

# Rename event --> promoter and day --> date_recorded
def rename_columns(df):
    df.columns = ["event_id", 
                  "promoter", 
                  "act", 
                  "category", 
                  "event_date", 
                  "venue",
                  "city", 
                  "country",
                  "marketplace",
                  "date_recorded",
                  "lowest_price_usd", 
                  "fees_included", 
                  "days_before_event" 
                  ]
    return df


#Remove "sg-"
def clean_id(df):
    df["event_id"] = df["event_id"].str.replace("sg-","")
    return df

# Create venue size column
def get_capacity(venues):
    api_key = "8653da244d4fee78c828be27ad5668606923c2937d494c980e0bf467e4ae97fb"
    snippets = {}
    sizes = {}

    for venue in venues:
        params = {
            "q": f"{venue} capacity, number of seats",
            "engine": "google",
            "api_key": api_key,
            }
        results = GoogleSearch(params).get_dict()

        if "organic_results" in results.keys():
            info = results["organic_results"][0]
            snippets[venue] = info["snippet"]
        else:
            print("Search a different key")

    CAPACITY_RE = re.compile(
        r'(?i)'
        r'(?:hold|accommodate|capacity (?:of|will be|is|ranging from))\s+'
        r'(?:(?:over|nearly|about|approximately|up to)\s+)?'
        r'(\d{1,3}(?:,\d{3})+|\d{3,6})'
        r'(?:\s*(?:to|-|–)\s*(\d{1,3}(?:,\d{3})+|\d{3,6}))?'            # groups 1-2 (2 = upper bound)
        r'|\b(?:seating for|seats|capacity[^\d.]{0,20}?)\s*'
        r'(?:(?:over|nearly|about|approximately|up to)\s+)?'
        r'(\d{1,3}(?:,\d{3})+|\d{3,6})'                                 # group 3
        r'|(\d{1,3}(?:,\d{3})+|\d{3,6})[ -]person capacity'             # group 4
        r'|(\d{1,3}(?:,\d{3})+|\d{3,6})(?:\s+\w+){0,2}?\s+seats?\b'     # group 5
        )

    for venue, value in snippets.items():
        m = CAPACITY_RE.search(value)
        if not m:
            sizes[venue] = None
        else:
            sizes[venue] = int(next(g for g in m.groups() if g).replace(',', ''))

    return sizes

def add_capacity(df):
    venues = list(df["venue"].unique())
    c = get_capacity(venues)
    df["venue_size"] = df["venue"].map(c)
    df["venue_size"] = df["venue_size"].astype("Int64")
    return df

# Create new columns (feature engineering) that will help to train the model better
def feature_engineering(df):
    # Create event month column
    df["event_date"] = pd.to_datetime(df["event_date"])
    df["date_recorded"] = pd.to_datetime(df["date_recorded"])
    df["event_month"] = df["event_date"].dt.month

    # Create state and region columns from city column
    uscities = pd.read_csv("uscities.csv").sort_values("population")  # biggest city wins for duplicate names
    city_to_state = dict(
        zip(uscities["city"], uscities["state_name"])
    )
    regions_inverted = {
        state: region
        for region, states in regions.items()
        for state in states
    }

    df["state"] = df["city"].map(city_to_state).where(df["country"] == "US")  # only US events get a state
    df["region"] = df["state"].map(regions_inverted)

    # Encode regions (categorical variables need to be boolean so the model can interpret them)
    # Note: there are actually four regions (northeast, midwest, south and west)
    # I used dummy encoding (https://towardsdatascience.com/encoding-categorical-variables-one-hot-vs-dummy-encoding-6d5b9c46e2db/)
    # to make the data simpler
    df["region"] = pd.Categorical(df["region"], categories=["midwest", "northeast", "south", "west"])
    df = pd.get_dummies(
        df,
        columns=["region"],
        drop_first=True)

    # Drop original fees_included column
    df.drop(columns = "fees_included", inplace=True)

    return df

# Get lowest price between the two marketplaces for each day until each event
def lowest_price(df):

    # Create blocks of data for each event
    distinct_events = df["event_id"].unique()
    blocks = pd.DataFrame()

    # Find the lowest price for each day
    for event in distinct_events:
        block = df[df["event_id"] == event]
        duplicate_dates = list(block["date_recorded"][block["date_recorded"].duplicated()])

        lowest_prices = {}


        for date in duplicate_dates:
            idxs = (list(block[block["date_recorded"] == date].index))
            lowest_price_idx = block.loc[idxs]["lowest_price_usd"].idxmin()
            lowest_prices[date] = {"marketplace": block.loc[lowest_price_idx, "marketplace"],
                                                "price": block.loc[lowest_price_idx, "lowest_price_usd"]
                                                }

        # Add the lowest price to the original block (replace rows with higher prices with lowest price and associated marketplace)
        block = block.drop_duplicates(subset="date_recorded")
        
        for date, info in lowest_prices.items():
            to_replace_idxs = list(block[block["date_recorded"] == date].index)
            block.loc[to_replace_idxs, "marketplace"] = info["marketplace"]
            block.loc[to_replace_idxs, "lowest_price_usd"] = info["price"]

        # Recreate original data frame with lowest absolute prices for each day
        blocks = pd.concat([blocks,block])


    return blocks


def create_dfs(file):
    # orignal df
    original_df = pd.read_csv(file)

# Need 2 copies - all_prices and best_prices
    all_prices = original_df.copy()

    # Transform to make all_prices
    all_prices = rename_columns(all_prices)
    all_prices = clean_id(all_prices)
    all_prices = add_capacity(all_prices)
    all_prices = feature_engineering(all_prices)


    # Take all_prices one step further to collapse rows into lowest prices and create best_prices
    best_prices = all_prices.copy()
    best_prices = lowest_price(best_prices)

    # Organize the columns for the final df
    best_prices = best_prices[["event_id", 
                            "promoter",
                                "act", 
                                "category",
                                "event_date",
                                "event_month",
                                "venue",
                                "venue_size",
                                "city",
                                "state",
                                "region_northeast",
                                "region_south",
                                "region_west",
                                "country",
                                "marketplace",
                                "date_recorded",
                                "lowest_price_usd",
                                "days_before_event"]]

    final_df = best_prices.copy()


    return original_df, all_prices, best_prices, final_df


