import pandas as pd
from transform import descriptions, regions
from transform import rename_columns, clean_id, get_capacity, add_capacity, feature_engineering, lowest_price 
from transform import create_dfs


# Look over all the functions you can use to check the data, then call them in the section at the end to inspect each file.

#------------------------------------------------------------------------------------------------
# Returns a list of all the columns in the dataframe and their descriptions taken from the website
# -----------------------------------------------------------------------------------------------
## Note: the "event" column --> "promoter" 
#          and "day" column --> "date_recorded" for clarity.
def data_dictionary():
    df = pd.DataFrame(descriptions.items(), columns = ["Column Name", "Description"])

    pd.set_option("display.max_colwidth", None)

    return df

# -----------------------------------------------------------------------------------------------
# Check the clean_id function cleans the event_id column
# -----------------------------------------------------------------------------------------------

# Make sure there is no "sg-" at the beginning of the ID
# Make sure all event_ids are unique

# If there are duplicates you could do some investigation to find out where

# (The "act" and "event_date" columns would be helpful to find distinct, unique events and 
# double check that each has a unique "event_id" as well.)

def check_ids(df):

    first_rows = df.drop_duplicates(subset="event_id", keep="first")

    print(f"Unique IDs: {list(df["event_id"].unique())}")

    print(f"Any duplicates: {any(first_rows["event_id"].duplicated())}")

    return 

# -----------------------------------------------------------------------------------------------
# See the block of data associated with each unique event
# -----------------------------------------------------------------------------------------------
def events(df, event_id=None):

    if not event_id:
        print(f"All Event IDs ({len(df["event_id"].unique())} events): ")
        print(pd.Series(df["event_id"].unique()))
        print("\n")

    else:
        event = df[df["event_id"] == event_id]
        return event[["event_id", "event_date", "promoter", "act", "lowest_price_usd", "days_before_event"]]
    
    return df[["event_id", "event_date", "act", "promoter", "days_before_event"]]

# -----------------------------------------------------------------------------------------------
# Find the lowest price between the two marketplaces for each day
# -----------------------------------------------------------------------------------------------
# We don't need to consider each marketplace separately, it is more useful to find the absolute lowest ticket price 
# for that day, no matter what marketplace it's on.

## Bonus: Look at the data before when it displayed ticket prices for both marketplaces vs. after it was collapsed 
#  into the lowest price for each day. Make sure it makes sense and you can see the changes (or note errors)
## Don't need to check all IDs, but just a few to make sure cleaning happened properly across the board

def check_lowest_prices(all_prices, best_prices):

    columns_of_interest = ["event_id", "act", "marketplace", "date_recorded", "lowest_price_usd", "days_before_event"]

    if all(all_prices["event_id"].unique() == best_prices["event_id"].unique()):
        distinct_events = pd.Series(best_prices["event_id"].unique()).astype(int)
    else:
         print("Event IDs are not consistent - make sure both data frames have the same events and IDs (call events() function to help)")

    print("Event IDs: ")
    print(distinct_events)
    selected = input("Select an event ID: ")

    while selected != "1":
        print("\n")
        original_block = all_prices[all_prices["event_id"] == selected]
        original_block = original_block[columns_of_interest]

        final_block = best_prices[best_prices["event_id"] == selected]
        final_block = final_block[columns_of_interest]

        print("Original data:")
        print(original_block)
        print("\n")

        print("Filtered data:")
        print(final_block)

        print("\n")
        print("1 - Check to make sure the correct lowest price for each day and its appropriate marketplace were added successfully")
        print("2 - Check to make sure days_before_event makes sense (16,15,14,13 etc. with no skips or errors)")

        print("\n")
        next = input("Type 'Y' to continue (or 1 to exit): ").upper()

        if next == "Y":
            print("\n")
            print("Input a New ID: ")
            print(distinct_events)
            selected = input("New ID (or type 1 to exit): ")

        else:
            break

    print("Completed")


# -----------------------------------------------------------------------------------------------
# Check to make sure the venue sizes make sense 
# -----------------------------------------------------------------------------------------------
# Look at the venue information and the venue_size number and see if it makes sense (large stadiums and arenas vs. small theaters etc.)

# Note there are some NA values where capacity could not be found with the API, but it shouldn't be a significant
# issue that would affect model training.
def check_venue_sizes(df, event_id=None):
    venue_info = df[["event_id", "promoter", "act", "venue", "venue_size"]]

    if not event_id:
        print(pd.Series(venue_info["event_id"].unique()))
    else:
        return venue_info[venue_info["event_id"] == event_id]

    return venue_info

#---------------------------------------------------------------------------
# Check to make sure new columns were created successfully and make sense 
#----------------------------------------------------------------------------
def check_feature_engineering(df, columns=None):

    if not columns:
        print("All columns:")
        print(pd.Series(df.columns))
        print("\n")
        print(f""" Engineered columns:
               "event_month"
               "venue_size"
               "state",
               "region_northeast",
               "region_south",
               "region_west"
        """)

        print("Call the function again with column names in a list as a parameter to inspect specific columns.")

    else:
        return df[columns]

# -----------------------------------------------------------------------------------------------
# Check data types of all columns
# -----------------------------------------------------------------------------------------------
# Returns all columns, their data types and a description of the column

## !!! Be sure to change incorrect data types !!! It is very important for the rest of the functions to
#   be working with the correct data type for each column. 

##  Check to make sure to check changes happened successfully
def check_data_types(df):
    data_types = df.dtypes.reset_index()
    data_types.columns = ["Column Name", "dtype"]
    data_types["Column_Description"] = descriptions.values()

    return data_types

# -----------------------------------------------------------------------------------------------
# Check values in categorical columns
# -----------------------------------------------------------------------------------------------
# Call the function once with the full data frame to get a list of columns you can use to get a more detailed view.

# (If you want you can do df.dtypes beforehand, construct a list of column names, and pass into the function 
# to skip the intermediary step.)

### Use the list to create a list of categorical columns. Columns with categorical variables are often going to be string columns.
### ex: ["event", "act", "category", "venue", "city", "country", "marketplace"]

# Then call again, this time also passing in the column_names parameter.
# Returns the column name, the different values within the column and their counts

## Make sure to fix near matches (ex: Kansas City, Kansas Cty)
## Make sure values within each column make sense and note anything that should be changed or removed

### Note: row counts might be describing more than one event: ex. John Mulaney may have performed on two different days,
### which might be the reason there are 27 rows (not bc we have data for 27 days out, but because there is data for two
### different John Mulaney performances)

def categories(df, column_names=None):
    results = pd.DataFrame()

    if not column_names:
        print("Choose columns to investigate: ")
        print(df.dtypes)
        print("\n")
        print("Call the function again using a list of column names this time as a parameter.")
        return
    
    for col in column_names:
        counts = df[col].value_counts().reset_index()
        counts.columns = ["Value", "Count"]
        counts["Column"] = col
        counts = counts[["Column", "Value", "Count"]]
        results = pd.concat([results, counts], ignore_index = True)

    return results

# -----------------------------------------------------------------------------------------------
# Check for missing values
# -----------------------------------------------------------------------------------------------

## Returns column name, number of missing values for each column and description of the column 
## Make sure to note if missing valus should removed, imputed or documented for consideration later

## Note: this dataset is pretty clean and only contains missing values in the venue_sizes column (and most of them make sense)
#        but it's always good to double check

def missing_values(df):
    missing_values = df.isna().sum().reset_index()
    missing_values.columns = ["Column Name", "Number of NA Values"]
    missing_values["Column Description"] = descriptions.values()

    return missing_values

# -----------------------------------------------------------------------------------------------
# Return duplicates
# -----------------------------------------------------------------------------------------------

# Return full row duplicates
# Return duplicated events (using event id, act, and date_recorded columns to check)
# Return duplicate ticket price recording days for each unique event_id
## Make a judgement about how many duplicates, whether they are a significant issue and what to do with them
def duplicates(df):
    full_row = df[df.duplicated()]
    duplicated_events = df[["event_id", "act", "date_recorded"]].duplicated()
    duplicate_days = df.groupby(["event_id", "date_recorded"]).size().duplicated()

    print(f"Full row duplicates: {not(full_row.empty)}")
    print(f"Duplicated events: {any(duplicated_events)}")
    print(f"Duplicate price recordings: {any(duplicate_days > 1)}")

    return
# -----------------------------------------------------------------------------------------------
# Check for outliers
# -----------------------------------------------------------------------------------------------

# Check there are no ticket prices of $0 or negative ticket prices
# Check to see how many values are within $200 of the highest ticket price in the data set
# Ex: the highest is $900, show ticket prices within $700-$900

def outliers(df):
    check_0 = df["lowest_price_usd"] <= 0 
    check_expensive = df["lowest_price_usd"] > (df["lowest_price_usd"].max() - 50)

    if check_0.any():
        return df.loc[check_0].reset_index()
    else:
        print("No rows found with price of $0 or negative price")


    if check_expensive.any():
        print("\n")
        print(f"Max ticket price: ${df['lowest_price_usd'].max()}")
        print("\n")
        print("Rows where lowest_price_usd is within $50 of the most expensive ticket in the data set:")
        print("(Check for obvious outliers that might affect the model.)")
        return df.loc[check_expensive].reset_index()
    else:
        print("No rows found within $50 of highest ticket price")

    return


 

# -----------------------------------------------------------------------------------------------
# Check to make sure the days_before_event column aligns with the event_date column correctly
# -----------------------------------------------------------------------------------------------
def check_days_before(df):
    df["date_recorded"] = df["date_recorded"].astype("datetime64[ns]")
    df["event_date"] = df["event_date"].astype("datetime64[ns]")

    check = pd.DataFrame({"act": df["act"],
                          "days_before_event": df["days_before_event"],
                          "calculated_days": (df["event_date"] - df["date_recorded"]).dt.days}, columns = ["act", "days_before_event", "calculated_days"])

    mask = check["days_before_event"] != check["calculated_days"]

    if mask.any():
        return check.index[mask]
    else:
        print("All days matched.")
        return 
       

#-------------------------------------------------------------------
# Use the functions to inspect and clean the data
#-------------------------------------------------------------------

# It is most helpful to open python in the terminal so you can actively look at and change the data frames with
# methods like df.head(), df.columns, df.describe(), etc.

# Make sure to check each of the files, there should be 5 in each folder assigned for a total of 10 CSVs.
# You can also check any other files if you want to

# Open python in the terminal and copy and paste this to start (without the "#"):
#-------------------------------------------------------------------------
##### from transform import create_dfs
##### from cleaning import *
##### file_path = "Comedy\comedy-2026-07.csv" #### <--- Insert a file path here
##### original_df, all_prices, best_prices, final_df = create_dfs(file_path)
#-------------------------------------------------------------------------

# You now have four variables (original_df, all_prices, best_prices, final_df) and you can 
# call the functions you want to use.

# For most functions you'll want to pass in final_df, but for some others original_df, all_prices or best_prices versions 
# will be more useful.

#------------------------------------------------------------------------
# All function names:
#-------------------------------------------------------------------------
# data_dictionary()
# check_ids(df)
# events(df, *event_id)   -- Returns all event IDs and a data frame containing all events
#                         -- Use x = events(final_df), then print x to get the data frame
#                         -- Then can use x["act"] , x.iloc[] etc. to inspect
#
#                         -- If you want you can call the function again with an event ID from the list like events(final_df, "17711155")
#                         -- to see just one event

# check_lowest_prices(all_prices, best_prices)
# check_venue_sizes(df, *event_id) -- Returns all event IDs and data frame
#                                  -- Similarly to other functions can use x = check_venue_sizes(final_df) and print x to get the data frame
#                                  -- Call the function again with event_id parameter to get individual events
#
# check_feature_engineering(df, columns) -- If columns parameter is not passed, prints all columns as well as engineered columns to help create a list
#                                        -- Create a list of column names
#                                        -- Call the function again as x = check_feature_engineering(final_df, columns) to get the data frame
#                                        -- Check that columns and values in the columns make sense
#
# check_data_types(df)
# categories(df, *column_names=None) -- Call the function once with just categories(final_df) or any other df
#                                    -- Then create a list of columns like [venue, marketplace]
#                                    -- Hint: Columns with categorical variables are often going to be string columns.
#                                    -- Call the function again and pass in column names as a parameter
#                                    -- Returns the column, the unique values within it and their counts
# missing_values(df)
# duplicates(df)                     
# outliers(df)                       
# check_days_before(df)              

# You can always just use the final_df or another data frame to manually to check as well


# Be sure to make changes as you go and note all changes so we can keep documentation to validate
# the data was cleaned effectively. 

#----------------------------------------------------------------------------------
# Keep a log of your changes here:

## theater-2026-07: 374 rows, 61 events. No duplicates, no $0/negative prices, days_before_event all correct.
# Max price $344 (Absinthe, Las Vegas), valid, kept.
# venue_size missing for 301/374 rows; propose dropping as a model feature (use proxies instead).
# Fixed transform.py crash when a region is missing from a file (categorical regions).
# Fixed state lookup: duplicate city names picked the wrong state (e.g. Las Vegas -> New Mexico,
#   Boston -> Virginia). Now uses the most populous match, and only US events get a state.
# date_recorded was stored as text; converted to datetime in transform.py.
#
#
#
#

















