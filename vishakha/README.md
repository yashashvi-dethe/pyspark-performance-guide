PySpark Practice Repository
1. Project Overview
This repository contains hands-on PySpark exercises covering DataFrame operations, Spark SQL, data transformations, file handling, and performance optimization.

The objective is to develop practical PySpark skills for Data Engineering projects.

Technologies Used
Technology	Version
Python	3.12.10
Apache Spark / PySpark	4.3.0
Java JDK	21
Hadoop Libraries	3.5.0
IDE	Visual Studio Code
Notebook Environment	Jupyter
2. Prerequisites
Install the following software:

Python 3.12
Java JDK 21
Visual Studio Code
Python extension for VS Code
Jupyter extension for VS Code
Verify Python


py -3.12 --version
Verify Java


java -version
Verify JAVA_HOME


echo $env:JAVA_HOME
3. Python Virtual Environment Setup
Navigate to the project directory:



cd "C:\Users\ASUS\OneDrive\Documents\practice\pyspark-performance-guide"
Create a virtual environment:



py -3.12 -m venv .venv
Verify Python:



.\.venv\Scripts\python.exe --version
Install Required Packages


.\.venv\Scripts\python.exe -m pip install --upgrade pip
 


.\.venv\Scripts\python.exe -m pip install pyspark==4.3.0 jupyter ipykernel pandas numpy pyarrow
Verify PySpark:



.\.venv\Scripts\python.exe -m pip show pyspark
List installed packages:



.\.venv\Scripts\python.exe -m pip list
4. Jupyter Kernel Configuration
Register the Python virtual environment:



.\.venv\Scripts\python.exe -m ipykernel install --user --name pyspark-practice --display-name "PySpark Practice (Python 3.12)"
In VS Code:

Open a .ipynb notebook.
Select the kernel at the top-right corner.
Select PySpark Practice (Python 3.12).
Verify the notebook environment:



import sys
 
print("Python Version:", sys.version)
print("Python Executable:", sys.executable)
5. Hadoop Configuration for Windows
PySpark uses Hadoop libraries for filesystem operations.

On Windows, some local filesystem operations require additional Hadoop utilities.

Required Directory Structure


C:\hadoop
    └── bin
        ├── winutils.exe
        └── hadoop.dll
Use Windows utilities compatible with Hadoop 3.5.0.

Security note: Windows Hadoop binaries obtained from community repositories are third-party executables. Verify their source and checksums before using them.

Configure HADOOP_HOME
In PowerShell:



$env:HADOOP_HOME = "C:\hadoop"


$env:Path = "C:\hadoop\bin;$env:Path"
To persist HADOOP_HOME for future sessions:



[Environment]::SetEnvironmentVariable(
    "HADOOP_HOME",
    "C:\hadoop",
    "User"
)
Verify:



Test-Path "C:\hadoop\bin\winutils.exe"


Test-Path "C:\hadoop\bin\hadoop.dll"
6. Fix Python Driver and Worker Version Mismatch
Error


[PYTHON_VERSION_MISMATCH]
 
Python in worker has different version: 3.15
than that in driver: 3.12
Root Cause
The Spark driver and Python workers were using different Python versions.

Solution
Configure both to use the same Python executable before initializing Spark.



import os
import sys
 
python_path = sys.executable
 
os.environ["PYSPARK_PYTHON"] = python_path
os.environ["PYSPARK_DRIVER_PYTHON"] = python_path
 
os.environ["HADOOP_HOME"] = r"C:\hadoop"
 
os.environ["PATH"] = (
    r"C:\hadoop\bin;" + os.environ["PATH"]
)
 
Important: Restart the notebook kernel before applying these settings if SparkSession was already initialized.

7. Reusable SparkSession Configuration
Create a Python file:



vishakha/spark_setup.py
 
Add:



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
 
Use in a notebook


from spark_setup import get_spark
 
spark = get_spark()


This avoids repeating SparkSession configuration in every notebook.

8. Creating a PySpark DataFrame


data = [
    (1, "Vishaka", 50000),
    (2, "Rahul", 60000),
    (3, "Priya", 70000)
]
 
columns = ["id", "name", "salary"]
 
df = spark.createDataFrame(data, columns)
 
df.show()
Expected Output


+---+-------+------+
| id|   name|salary|
+---+-------+------+
|  1|Vishaka| 50000|
|  2|  Rahul| 60000|
|  3|  Priya| 70000|
+---+-------+------+
9. Saving a DataFrame as CSV
Standard PySpark CSV Export


df.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("emp_output")
Spark creates an output directory:



emp_output/
    ├── part-00000-xxxxx.csv
    ├── _SUCCESS
    └── .crc files
This is normal Spark behavior.

Export Using a Single Partition


df.coalesce(1).write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("emp_output")
coalesce(1) reduces the output to one partition, but Spark still creates a directory.

10. Save as a Single CSV File
For small practice datasets, use the following helper.



from pathlib import Path
import shutil
import tempfile
 
 
def save_single_csv(df, filename):
 
    output_file = Path(filename).resolve()
 
    with tempfile.TemporaryDirectory(dir=".") as temp_dir:
 
        temp_path = Path(temp_dir).resolve()
 
        (
            df.coalesce(1)
            .write
            .mode("overwrite")
            .option("header", "true")
            .csv(str(temp_path))
        )
 
        part_file = next(temp_path.glob("part-*.csv"))
 
        if output_file.exists():
            output_file.unlink()
 
        shutil.move(str(part_file), str(output_file))
 
    print(f"CSV saved successfully: {output_file}")
Usage


save_single_csv(df, "data.csv")
Output


data.csv
Note: This approach is intended for small datasets. Large-scale Spark pipelines should generally retain distributed output.

11. Common Errors and Solutions
Error	Cause	Solution
ModuleNotFoundError: pyspark	PySpark missing from selected environment	Install PySpark in the correct environment
Hadoop home directory does not exist	Invalid Hadoop directory	Configure HADOOP_HOME
winutils.exe not found	Missing Windows Hadoop utility	Install compatible Windows utilities
PYTHON_VERSION_MISMATCH	Driver and worker use different Python versions	Configure PYSPARK_PYTHON
Python worker exited unexpectedly	Python worker process failed	Check worker configuration and detailed traceback
CSV output creates a folder	Default Spark file-writing behavior	Use a single-file export helper when required
12. Recommended Project Structure


pyspark-performance-guide/
│
├── .venv/
│
├── vishakha/
│   ├── spark_setup.py
│   ├── demo.ipynb
│   ├── issue1.ipynb
│   ├── issue5.ipynb
│   ├── pyspark.py
│   └── data.csv
│
├── yashashvi/
│
├── README.md
│
└── .gitignore
Recommended .gitignore


.venv/
__pycache__/
.ipynb_checkpoints/
*.pyc
13. PySpark Learning Roadmap
Beginner
Spark architecture
SparkSession
DataFrame creation
Schema definition
Reading and writing CSV files
Intermediate
Filtering and selecting columns
withColumn()
Aggregations
Joins
Window functions
Handling null values
Advanced
Partitioning and repartitioning
Caching and persistence
Lazy evaluation
Shuffle operations
Query execution plans
Performance optimization
Data Engineering Practice
ETL pipelines
Data validation
Data transformations
Spark SQL
Incremental data processing
Real-world data engineering scenarios
14. Key Takeaways
Python 3.12 and Java 21 are used for local PySpark development.
PySpark 4.3.0 is installed in the project environment.
Hadoop 3.5.0 Windows utilities support local filesystem operations.
Spark drivers and Python workers must use compatible Python versions.
Spark normally writes CSV output into directories.
coalesce(1) creates one output partition, not a directly named CSV file.
Reusable setup functions reduce repeated notebook configuration.