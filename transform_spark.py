import sys
from pyspark.sql import SparkSession, functions as F
from config import staging_dir, BASE_PATH

day = sys.argv[1]                      # e.g. 2026-12-06
spark = SparkSession.builder.appName("air_quality").master("local[*]").getOrCreate()

air = spark.read.csv(str(staging_dir(day) / "*_air.csv"), header=True, inferSchema=True)
weather = spark.read.csv(str(staging_dir(day) / "*_weather.csv"), header=True, inferSchema=True)

df = (air.join(weather, on=["city", "time"], how="inner")
         .withColumn("time", F.to_timestamp("time"))
         .filter(F.col("pm2_5").isNotNull())
         .withColumn("date", F.to_date("time")))

df.explain()                           # see the plan Spark built
print(df.count())                      # ACTION: now it actually runs

(df.groupBy("city")
   .agg(F.round(F.avg("pm2_5"), 1).alias("avg_pm25"))
   .orderBy(F.desc("avg_pm25"))
   .show())

df.write.mode("overwrite").parquet(str(BASE_PATH / "data" / "spark_clean" / day))
spark.stop()