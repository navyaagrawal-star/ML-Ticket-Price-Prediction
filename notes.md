This is a notes page just for us while we work together to keep track of progress, changes, ideas, etc.

Machine Learning Lifecycle: https://www.geeksforgeeks.org/machine-learning/machine-learning-lifecycle/

### 1: Problem definition
-the basic problem we are solving is optimizing the best time to buy a last-minute ticket for an event
-add more here when we are finalizing the README and explaining the results

### 2: Data collection
-collected from https://tixinfo.com/price-index/past-events
-add more details about the data quality, size, etc. here later
-we should probably also make a data dictionary with the column names and what they mean


### 3: Data Cleaning
Split by category 
    Rachael: Comedy, Concerts
    Navya: Sports, Theater

**Basic Cleaning and Processing Rules**
Check data types (strings, integers, datetimes, boolean)
    -the actual data type in the data frame should match the expected data type from the column

Check for NA missing values
    -record what to do with them (impute/infer, ignore, delete or note for the final README)

Check for duplicates and near-duplicates
    -record so we can review together before removing

Check for outliers
    -prices of $0, negative prices, extremely high prices like $99,999 which may have come from data collection errors and record what to do with them
    -check for very large price spikes - they aren't necessarily a problem, but are important to note (for example a $3,000 concert ticket might be unsual but completely valid and important for the model)

Check formats
    -verify that date formats are consistent (in this data it should be YYYY-MM-DD)
    -check to make sure `days_before_event` column is accurate (days_before_event should be event_date - day)
    -check to make sure `day` column is before the `event_date` (prices shouldn't be recorded after the event as already happened)
    -check to make sure categorical variables only include expected values (for example, `category` should only be "Comedy", "Concerts, "Sports" or "Theater". can use .value_counts() to see what the different values in each column)
    
Other changes
    -remove the "sg-" in the ID column so we can work with an integer
    -make sure each ID is unique (if not, we can manually create an `event_id` column)
    -be aware that for specific events there might be multiple blocks of rows corresponding to data from different marketplaces. check the `event date` column to make sure you are looking at one event, then check the `marketplace` column to make sure you understand how the data is organized for different marketplaces for that one event.

**Requirements:**
    -Make sure to document and record all cleaning steps and changes you make so we can be on the same page and consistent across all files. It will also make our lives a lot easier for writing the final README if we can go back and see documentation of all changes that were made between the both of us
    -I created a cleaning sheet for us: https://docs.google.com/spreadsheets/d/1qgCROiqoZW8UKbZDseaUPOHylnQ0c5FY20QdTv2nZqo/edit?usp=sharing (let me know if this works)
    -Before deleting anything be sure to check row counts before and after just to make sure rows were deleted properly

Once we have both cleaned our selected data, we can review each other's work and do some validation to make sure everything is consistent.

**Data Validation**
    -Verify all cleaned files contain the same columns
    -Verify columns appear in the same order
    -Verify data types match across all datasets
    -Record rows before cleaning
    -Record rows after cleaning
    -Compare percentage removed
    -Confirm duplicate count is 0
    -Check for missing IDs
    -Ensure each ID is unique
    -Check min/max values for numeric columns
    -Check that categories are only expected values for categorical columns
    -Look for typos, capitalization, standard numerical and datetime formats
    -Make sure same cleaning decisions were applied
    -Make sure same documentation was recorded
    -Make sure any questionable rows are discussed before removal

Data validation summary table and check:
(will add to our cleaning spreadsheet doc once we have both done all the cleaning)

### 4: Exploratory Data Analysis
-this doesn't have to be too extensive for this project, we don't need a lot of statistics just a basic understanding of distributions and patterns. Mostly I think it will just help us decide what features and models to use

I was thinking we could start with this and then continue to training, testing, validation etc. later! I just didn't want to put too much information right away so it's manageable for us.
