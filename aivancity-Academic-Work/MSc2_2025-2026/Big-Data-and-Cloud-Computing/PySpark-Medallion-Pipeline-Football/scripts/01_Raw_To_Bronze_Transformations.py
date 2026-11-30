# Databricks notebook source
# 1. Define the path using a wildcard (*) to include all CSV files in the folder
raw_folder_path = "/Volumes/football_matches_catalog/raw/raw_files/*.csv"

# 2. Read all CSV files into a single DataFrame
# Spark will automatically infer the schema from the files and combine them
df_all_matches = (spark.read.format("csv")
                  .option("header", "true")
                  .option("inferSchema", "true") # Recommended to ensure correct data types
                  .load(raw_folder_path))

# COMMAND ----------

# Optional: Check the count to ensure all ~25 files were loaded
print(f"Total rows loaded: {df_all_matches.count()}")
display(df_all_matches)

# COMMAND ----------

# 3. Path to the bronze layer table
bronze_table_name = "football_matches_catalog.bronze.football_matches"

# 4. Save the combined data as a single Delta table
# We use 'overwrite' to ensure the table is fresh with all historical data
(df_all_matches.write.format("delta")
 .mode("overwrite")
 .option("overwriteSchema", "true") # Useful if column types vary slightly across files
 .saveAsTable(bronze_table_name))