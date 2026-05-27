@echo off
set HADOOP_HOME=D:\Spark\hadoop-2.7.1
set JAVA_HOME=C:\Program Files\Java\jre-1.8
set PATH=%HADOOP_HOME%\bin;%HADOOP_HOME%\sbin;%PATH%

echo Starting HDFS...
start-dfs.cmd
echo Done. Verify with: hdfs dfs -ls /
pause