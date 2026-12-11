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
    "venue_type": "Kind of venue from its name: stadium, arena, theater, club, amphitheater, music venue, casino/hotel or other", # added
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
    # IDs come with different source prefixes (sg-, tn-, ht-, tm-), not just "sg-". Remove any of them.
    # (Checked: no two events end up with the same number after removing the prefix.)
    df["event_id"] = df["event_id"].str.replace(r"^[a-z]+-", "", regex=True)
    df["country"] = df["country"].replace({"Canada": "CA"})
    return df

# Create venue size column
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

VENUE_CACHE = "venue_sizes.csv"


def parse_capacity(text):
    m = CAPACITY_RE.search(text or "")
    if not m:
        return None
    return int(next(g for g in m.groups() if g).replace(",", ""))


def search_venue(venue, api_key):
    """One Google search per venue. Returns (size, source_text), or None if the search itself failed
    (bad key, out of searches, network), so that venue is retried next time instead of saved as blank."""
    params = {"q": f"{venue} capacity, number of seats", "engine": "google", "api_key": api_key}
    try:
        results = GoogleSearch(params).get_dict()
    except Exception as e:
        print(f"  search failed for {venue}: {e}")
        return None
    if "error" in results:
        print(f"  search failed for {venue}: {results['error']}")
        return None

    # Check every place Google might show the capacity, not just the first result
    texts = []
    kg = results.get("knowledge_graph", {})
    texts += [str(v) for k, v in kg.items() if "capacity" in k.lower()]
    ab = results.get("answer_box", {})
    texts += [str(ab.get(k, "")) for k in ("answer", "snippet")]
    texts += [r.get("snippet", "") for r in results.get("organic_results", [])[:3]]

    for t in texts:
        size = parse_capacity(t)
        if size:
            return size, t
    return None, (texts[0] if texts else "")  # searched fine, but no number found: saved as blank


def get_capacity(venues):
    """Look up venue capacities, using venue_sizes.csv so each venue is only ever searched once."""
    from concurrent.futures import ThreadPoolExecutor
    import os

    api_key = os.environ.get("SERPAPI_KEY", "8653da244d4fee78c828be27ad5668606923c2937d494c980e0bf467e4ae97fb")

    if os.path.exists(VENUE_CACHE):
        cache = pd.read_csv(VENUE_CACHE)
    else:
        cache = pd.DataFrame(columns=["venue", "venue_size", "source_text"])
    known = set(cache["venue"])
    todo = [v for v in venues if v not in known]

    if todo:
        print(f"Looking up {len(todo)} new venues ({len(venues) - len(todo)} already saved)...")
        first = search_venue(todo[0], api_key)  # test the key once before searching everything
        if first is None:
            print("  Venue search is unavailable (key out of searches?). Skipping lookups; venue_size stays blank.")
            found = [None] * len(todo)
        else:
            with ThreadPoolExecutor(max_workers=8) as pool:
                found = [first] + list(pool.map(lambda v: search_venue(v, api_key), todo[1:]))
        new_rows = [{"venue": v, "venue_size": r[0], "source_text": r[1]}
                    for v, r in zip(todo, found) if r is not None]
        if new_rows:
            cache = pd.concat([cache, pd.DataFrame(new_rows)], ignore_index=True)
            cache.to_csv(VENUE_CACHE, index=False)
        failed = sum(r is None for r in found)
        if failed:
            print(f"  {failed} searches failed; those venues will be retried next run")

    sizes = dict(zip(cache["venue"], cache["venue_size"]))
    return {v: sizes.get(v) for v in venues}

def add_capacity(df):
    venues = list(df["venue"].unique())
    c = get_capacity(venues)
    df["venue_size"] = pd.to_numeric(df["venue"].map(c), errors="coerce").round().astype("Int64")
    return df

# Venue type from the venue name (stadium / arena / theater / club ...).
# Stands in for venue size: covers ~93% of events with no API calls. Unclear names -> "other".
def venue_type(venue, category=""):
    v = str(venue).lower()
    sports = str(category).lower() == "sports"
    has = lambda *w: any(re.search(rf"\b{x}", v) for x in w)
    if has("fieldhouse", "coliseum", "colosseum", "arena", "sphere", "saddledome") or "forum" in v:
        return "arena"
    if has("stadium", "ballpark", "speedway", "raceway", "bowl\\b"):
        return "stadium"
    if has("amphithea", "pavilion", "lawn", "amp\\b", "outdoor"):
        return "amphitheater"
    if has("comedy", "improv", "laugh", "funny bone", "punch line", "magician", "club", "tavern",
           "bar\\b", "pub\\b", "cellar", "brewery", "saloon"):
        return "club"
    if has("fillmore", "house of blues", "ballroom", "palladium", "live\\b", "armory", "tabernacle",
           "rooftop", "terminal", "salt shed"):
        return "music venue"
    if has("theat", "teatro", "playhouse", "opera", "stage", "auditorium", "hall", "showroom", "showlounge",
           "cabaret", "performing arts", "spiegeltent", "opry", "concert", "paramount", "palace",
           "masonic", "globe", "studio"):
        return "theater"
    if sports and has("field", "park", "center", "centre", "garden", "place", "dome"):
        return "stadium" if has("field", "park") else "arena"
    if has("garden", "center", "centre", "dome"):
        return "theater" if has("cultural", "civic", "community", "arts", "convention") else "arena"
    if has("casino", "resort", "hotel", "wynn", "horseshoe"):
        return "casino/hotel"
    if has("field", "park"):
        return "stadium"
    return "other"

# Create new columns (feature engineering) that will help to train the model better
def feature_engineering(df):
    # Create event month column
    df["event_date"] = pd.to_datetime(df["event_date"])
    df["date_recorded"] = pd.to_datetime(df["date_recorded"])
    df["event_month"] = df["event_date"].dt.month

    # Create venue type column
    df["venue_type"] = [venue_type(v, c) for v, c in zip(df["venue"], df["category"])]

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

    # City names spelled differently from uscities.csv, plus small towns that are not in it
    city_fixes = {"Saint Paul": "St. Paul", "Washington DC": "Washington", "Winston Salem": "Winston-Salem"}
    small_towns = {"Foxborough": "Massachusetts", "Norwell": "Massachusetts", "Uncasville": "Connecticut",
                   "East Hartford": "Connecticut", "Piscataway": "New Jersey", "Babylon": "New York",
                   "Purchase": "New York", "Derry Township": "Pennsylvania"}
    city_to_state.update(small_towns)
    df["state"] = df["city"].replace(city_fixes).map(city_to_state).where(df["country"] == "US")  # only US events get a state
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
                                "venue_type",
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


