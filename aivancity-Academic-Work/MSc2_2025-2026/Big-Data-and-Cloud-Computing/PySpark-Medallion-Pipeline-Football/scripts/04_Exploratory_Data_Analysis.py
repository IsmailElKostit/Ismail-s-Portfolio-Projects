# Databricks notebook source
from pyspark.sql.functions import col
from pyspark.sql import functions as F
from pyspark.sql.window import Window

# COMMAND ----------

# Load the league ranking data from the Gold table
df_football_ranking = spark.read.table("football_matches_catalog.gold.football_matches_ranking")
display(df_football_ranking)

# COMMAND ----------

from pyspark.sql.functions import col

# Create the champions table from df_football_ranking
df_champions_by_season = (
    df_football_ranking
    .filter(col("TeamPosition") == 1)
    .drop("TeamPosition")
    .orderBy("Season")
)

display(df_champions_by_season)

# COMMAND ----------

from pyspark.sql.functions import col, count

# 1. Filter for champions and calculate total titles per team
df_titles_by_team = (
    df_football_ranking
    .filter(col("TeamPosition") == 1)
    .groupBy("Team")
    .agg(count("*").alias("Titles"))
    # 2. Sort by Titles (descending) and then by Team name (alphabetically)
    .orderBy(col("Titles").desc(), col("Team").asc())
)

# 3. Display the final leaderboard
display(df_titles_by_team)

# COMMAND ----------

from pyspark.sql.window import Window
from pyspark.sql.functions import row_number, col

# 1. Define a window partitioned by Season, ordered by GoalsScored descending
attack_window = Window.partitionBy("Season").orderBy(col("GoalsScored").desc())

# 2. Rank teams within each season based on goals scored
df_best_attack_by_season = (
    df_football_ranking
    .withColumn("AttackRank", row_number().over(attack_window))
    # 3. Filter for teams in position 1 (highest GoalsScored)
    .filter(col("AttackRank") == 1)
    # 4. Select and order the requested columns
    .select("Season", "Team", "GoalsScored")
    .orderBy("Season")
)

# 5. Display the result
display(df_best_attack_by_season)