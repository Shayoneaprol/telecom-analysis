@echo off
set HADOOP_HOME=D:\Spark\hadoop-2.7.1
set PATH=%HADOOP_HOME%\bin;%HADOOP_HOME%\sbin;%PATH%

echo Uploading data to HDFS...
hdfs dfs -mkdir -p /user/hadoop/telecom_data
hdfs dfs -put D:\claude_code\telecom-analysis\data\*.txt /user/hadoop/telecom_data/
if errorlevel 1 (
    echo FAILED! Is HDFS running?
) else (
    echo SUCCESS!
)
pause