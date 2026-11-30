# Databricks notebook source
from pyspark.sql.functions import *

# COMMAND ----------

# Read data from the Bronze table
df_silver = spark.read.table("football_matches_catalog.bronze.football_matches")

# COMMAND ----------

display(df_silver)

# COMMAND ----------

from pyspark.sql.functions import col, to_date

# 1. Filter for Division 'D1'
df_silver = df_silver.filter(col("Div") == "D1")

# 2. Cast Match_ID, FTHG, and FTAG to Integer
# 3. Rename columns for better readability (FTHG -> HomeTeamGoals, etc.)
# 4. Convert Date string to DateType (yyyy-MM-dd)
df_silver = df_silver.select(
    col("Match_ID").cast("int"),
    col("Div"),
    col("Season"),
    to_date(col("Date"), "yyyy-MM-dd").alias("Date"),
    col("HomeTeam"),
    col("AwayTeam"),
    col("FTHG").cast("int").alias("HomeTeamGoals"),
    col("FTAG").cast("int").alias("AwayTeamGoals"),
    col("FTR").alias("FinalResult")
)

# COMMAND ----------

# Display the transformed silver dataframe
display(df_silver)

# COMMAND ----------

# Save the DataFrame as a Delta table in the Silver layer, partitioned by Season
df_silver.write.format("delta") \
.mode("overwrite") \
.option("overwriteSchema", "true") \
.partitionBy("Season") \
.saveAsTable("football_matches_catalog.silver.football_matches")