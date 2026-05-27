@echo off
set HADOOP_HOME=D:\Spark\hadoop-2.7.1
set SPARK_HOME=D:\Spark\spark-2.3.3-bin-hadoop2.7
set PATH=%SPARK_HOME%\bin;%HADOOP_HOME%\bin;%HADOOP_HOME%\sbin;%PATH%

echo [1/3] Upload data to HDFS...
hdfs dfs -mkdir -p /user/hadoop/telecom_data
hdfs dfs -put D:\claude_code\telecom-analysis\data\*.txt /user/hadoop/telecom_data/
if errorlevel 1 (
    echo HDFS upload failed! Is HDFS running?
    pause
    exit /b 1
)

echo [2/3] Compile Spark program...
cd /d D:\claude_code\telecom-analysis\spark
sbt package
if errorlevel 1 (
    echo Compile failed!
    pause
    exit /b 1
)

echo [3/3] Run Spark analysis...
spark-submit --class UserBehaviorAnalysis --master local[*] target\scala-2.11\userbehavioranalysis_2.11-1.0.jar

echo Done! Data written to MySQL telecom database.
pause