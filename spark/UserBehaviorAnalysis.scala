import org.apache.spark.sql.SparkSession
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._

object UserBehaviorAnalysis {
  def main(args: Array[String]): Unit = {
    val spark = SparkSession.builder()
      .appName("UserBehaviorAnalysis")
      .master("local[*]")
      .getOrCreate()

    import spark.implicits._

    val schema = StructType(Array(
      StructField("areacode", StringType, true),
      StructField("requestinfo", StringType, true),
      StructField("requesttime", StringType, true),
      StructField("requesttype", StringType, true),
      StructField("requestip", StringType, true),
      StructField("logid", StringType, true)
    ))

    val inputPath = "hdfs://localhost:9000/user/hadoop/telecom_data/*.txt"

    val rawDF = spark.read.textFile(inputPath)

    val parsedDF = rawDF
      .select(from_json($"value", schema).as("data"))
      .select("data.*")

    val extractChannelno = spark.udf.register("extractChannelno", (requestinfo: String) => {
      if (requestinfo == null || requestinfo.isEmpty) "0"
      else {
        val pattern = """"channelno":"(\d+)"""".r
        pattern.findFirstMatchIn(requestinfo).map(_.group(1)).getOrElse("0")
      }
    })

    val cleanDF = parsedDF.withColumn("channelno", extractChannelno($"requestinfo"))
      .select(
        $"areacode".cast("int").as("area"),
        $"requesttype".cast("int").as("request_type"),
        $"channelno".cast("int").as("channel"),
        $"requesttime".as("login_time"),
        $"requestip".as("ip"),
        input_file_name().as("filename")
      )

    val userDF = cleanDF.withColumn("user_id",
      regexp_extract($"filename", """(\d+)\.txt$""", 1).cast("int"))
      .filter($"user_id".isNotNull)

    val sumDF = userDF.groupBy("user_id").agg(
      count("*").as("login_count"),
      sum(lit(30)).as("online_duration")
    )

    val detailDF = userDF.groupBy("user_id").agg(
      min("login_time").as("first_login_time"),
      sum(lit(30)).as("online_duration")
    )

    val jdbcUrl = "jdbc:mysql://localhost:3306/telecom?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true"
    val jdbcProps = new java.util.Properties()
    jdbcProps.setProperty("user", "root")
    jdbcProps.setProperty("password", "Shayone214515")
    jdbcProps.setProperty("driver", "com.mysql.cj.jdbc.Driver")

    userDF.select("user_id", "login_time", "ip", "area", "request_type", "channel")
      .write.mode("overwrite").jdbc(jdbcUrl, "cleanMap", jdbcProps)

    sumDF.write.mode("overwrite").jdbc(jdbcUrl, "sum", jdbcProps)

    detailDF.write.mode("overwrite").jdbc(jdbcUrl, "detail", jdbcProps)

    println("Analysis complete! Data written to MySQL.")

    spark.stop()
  }
}
