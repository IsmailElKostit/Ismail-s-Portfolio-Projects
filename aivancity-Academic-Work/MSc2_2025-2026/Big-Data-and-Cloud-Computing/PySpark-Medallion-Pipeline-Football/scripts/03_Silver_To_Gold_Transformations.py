# Databricks notebook source
# Read data from the Silver table
df_silver_football_matches = spark.read.table("football_matches_catalog.silver.football_matches")

# COMMAND ----------

display(df_silver_football_matches)

# COMMAND ----------

from pyspark.sql.functions import col, sum, when

# Compute statistics for home matches (per season, per team)
df_home_team_stats = (
    df_silver_football_matches
    .withColumnRenamed("HomeTeam", "Team")
    .groupBy("Season", "Team")
    .agg(
        sum("HomeTeamGoals").alias("GoalsScored"),
        sum("AwayTeamGoals").alias("GoalsAgainst"),
        sum(when(col("FinalResult") == "H", 1).otherwise(0)).alias("Win"),
        sum(when(col("FinalResult") == "A", 1).otherwise(0)).alias("Loss"),
        sum(when(col("FinalResult") == "D", 1).otherwise(0)).alias("Tie")
    )
)

# COMMAND ----------

# Display the result to verify
display(df_home_team_stats)

# COMMAND ----------

from pyspark.sql.functions import col, sum, when

# Compute statistics for away matches (per season, per team)
df_away_team_stats = (
    df_silver_football_matches
    .withColumnRenamed("AwayTeam", "Team")
    .groupBy("Season", "Team")
    .agg(
        sum("AwayTeamGoals").alias("GoalsScored"),
        sum("HomeTeamGoals").alias("GoalsAgainst"),
        sum(when(col("FinalResult") == "A", 1).otherwise(0)).alias("Win"),
        sum(when(col("FinalResult") == "H", 1).otherwise(0)).alias("Loss"),
        sum(when(col("FinalResult") == "D", 1).otherwise(0)).alias("Tie")
    )
)

# COMMAND ----------

# Display the away statistics
display(df_away_team_stats)

# COMMAND ----------

from pyspark.sql.functions import sum

# 1. Merge the home and away tables using union
df_combined_stats = df_home_team_stats.union(df_away_team_stats)

# 2. Group by Season and Team and sum the stats
df_season_team_agg_stats = (
    df_combined_stats
    .groupBy("Season", "Team")
    .agg(
        sum("GoalsScored").alias("GoalsScored"),
        sum("GoalsAgainst").alias("GoalsAgainst"),
        sum("Win").alias("Win"),
        sum("Loss").alias("Loss"),
        sum("Tie").alias("Tie")
    )
)

# COMMAND ----------

# 3. Display the final aggregated table
display(df_season_team_agg_stats)

# COMMAND ----------

from pyspark.sql.functions import col, round

# 1. Create the enriched stats table with GoalDifferentials and WinPercentage
df_season_team_enriched_stats = (
    df_season_team_agg_stats
    .withColumn("GoalDifferentials", col("GoalsScored") - col("GoalsAgainst"))
    .withColumn("WinPercentage", 
        round((col("Win") / (col("Win") + col("Loss") + col("Tie"))) * 100, 2)
    )
)

# COMMAND ----------

# 2. Display the updated enriched table
display(df_season_team_enriched_stats)

# COMMAND ----------

from pyspark.sql.window import Window
from pyspark.sql.functions import row_number, col

# 1. Define the Window Specification
# Partition by 'Season' to reset the rank for each year
# Order by 'Win' descending, then 'GoalDifferentials' descending
windowSpec = Window.partitionBy("Season").orderBy(
    col("Win").desc(), 
    col("GoalDifferentials").desc()
)

# 2. Apply the rank function to create the TeamPosition column
df_gold_team_rankings = (
    df_season_team_enriched_stats
    .withColumn("TeamPosition", row_number().over(windowSpec))
    # Optional: Sort the final view so it's easy to read by Season and Rank
    .orderBy("Season", "TeamPosition")
)

# 3. Display the final rankings
display(df_gold_team_rankings)

# COMMAND ----------

# Write the final Gold-layer ranking table
df_gold_team_rankings.write.format("delta").mode("overwrite").saveAsTable("football_matches_catalog.gold.football_matches_ranking")