import os
import sys
 
from pyspark.sql import SparkSession
 
 
def get_spark():
 
    python_path = sys.executable
 
    os.environ["PYSPARK_PYTHON"] = python_path
    os.environ["PYSPARK_DRIVER_PYTHON"] = python_path
    os.environ["HADOOP_HOME"] = r"C:\hadoop"
 
    os.environ["PATH"] = (
        r"C:\hadoop\bin;" + os.environ["PATH"]
    )
 
    spark = (
        SparkSession.builder
        .appName("PySparkPractice")
        .master("local[2]")
        .config("spark.pyspark.python", python_path)
        .getOrCreate()
    )
 
    return spark
 
# Use in a notebook


# from spark_setup import get_spark
 
# spark = get_spark()