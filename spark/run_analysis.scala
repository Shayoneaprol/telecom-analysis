import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._

def exitSpark() = { spark.stop(); System.exit(0) }

def extractJsonValue(line: String, key: String): String = {
  val searchKey = "\"" + key + "\":\""
  val idx1 = line.indexOf(searchKey)
  if (idx1 >= 0) {
    val start = idx1 + searchKey.length
    var end = start
    var escaped = false
    while (end < line.length && (escaped || line.charAt(end) != '\"')) {
      if (line.charAt(end) == '\\') escaped = !escaped else escaped = false
      end += 1
    }
    line.substring(start, end).replace("\\\"", "\"").replace("\\\\", "\\")
  } else ""
}

def parseLine(line: String, filename: String): Array[Any] = {
  try {
    val area = Integer.valueOf(extractJsonValue(line, "areacode"))
    val reqType = Integer.valueOf(extractJsonValue(line, "requesttype"))
    val reqInfo = extractJsonValue(line, "requestinfo")
    val loginTime = extractJsonValue(line, "requesttime")
    val ip = extractJsonValue(line, "requestip")
    val channel = if (reqInfo.nonEmpty) {
      val ck = "\"channelno\":\""
      val ci = reqInfo.indexOf(ck)
      if (ci >= 0) {
        val cs = ci + ck.length; val ce = reqInfo.indexOf("\"", cs)
        if (ce >= 0) Integer.valueOf(reqInfo.substring(cs, ce)) else 0
      } else 0
    } else 0
    Array(area, reqType, channel, loginTime, ip, filename)
  } catch { case _: Exception => Array(0, 0, 0, "", "", filename) }
}

val schema = StructType(Array(
  StructField("area", IntegerType, true), StructField("request_type", IntegerType, true),
  StructField("channel", IntegerType, true), StructField("login_time", StringType, true),
  StructField("ip", StringType, true), StructField("filename", StringType, true)
))

val rawRDD = sc.textFile("hdfs://localhost:9000/user/hadoop/telecom_data/*.txt")

val indexedRDD = rawRDD.zipWithIndex().map { case (line, idx) => parseLine(line, "file_%d.txt".format(idx / 1001 + 1)) }

val cleanDF = spark.createDataFrame(indexedRDD.map(r => org.apache.spark.sql.Row(r(0), r(1), r(2), r(3), r(4), r(5))), schema)

val userDF = cleanDF.withColumn("user_id", regexp_extract($"filename", """(\d+)""", 1).cast("int"))

val sumDF = userDF.groupBy("user_id").agg(count("*").as("login_count"), sum(lit(30)).as("online_duration"))

val detailDF = userDF.groupBy("user_id").agg(min("login_time").as("first_login_time"), sum(lit(30)).as("online_duration"))

val jdbcUrl = "jdbc:mysql://localhost:3306/telecom?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true"

val jdbcProps = new java.util.Properties()
jdbcProps.setProperty("user", "root")
jdbcProps.setProperty("password", "Shayone214515")
jdbcProps.setProperty("driver", "com.mysql.jdbc.Driver")

userDF.select("user_id", "login_time", "ip", "area", "request_type", "channel").write.mode("overwrite").jdbc(jdbcUrl, "cleanMap", jdbcProps)

sumDF.write.mode("overwrite").jdbc(jdbcUrl, "sum", jdbcProps)

detailDF.write.mode("overwrite").jdbc(jdbcUrl, "detail", jdbcProps)

exitSpark()