# Microsoft Fabric Notebook: Transform Data for Silver
# Purpose: Read raw CSV files from the Bronze layer and load cleaned data into a Silver Delta table.

from pyspark.sql.types import *
from pyspark.sql.functions import when, lit, col, current_timestamp, input_file_name
from delta.tables import *

# 1. Define raw order schema
orderSchema = StructType([
    StructField("SalesOrderNumber", StringType()),
    StructField("SalesOrderLineNumber", IntegerType()),
    StructField("OrderDate", DateType()),
    StructField("CustomerName", StringType()),
    StructField("Email", StringType()),
    StructField("Item", StringType()),
    StructField("Quantity", IntegerType()),
    StructField("UnitPrice", FloatType()),
    StructField("Tax", FloatType())
])

# 2. Read all CSV files from the Bronze folder
bronze_path = "Files/bronze/*.csv"

df = (
    spark.read.format("csv")
    .option("header", "false")
    .schema(orderSchema)
    .load(bronze_path)
)

# 3. Add lineage, quality, and audit fields
silver_df = (
    df.withColumn("FileName", input_file_name())
      .withColumn("IsFlagged", when(col("OrderDate") < "2019-08-01", True).otherwise(False))
      .withColumn("CreatedTS", current_timestamp())
      .withColumn("ModifiedTS", current_timestamp())
      .withColumn(
          "CustomerName",
          when((col("CustomerName").isNull()) | (col("CustomerName") == ""), lit("Unknown"))
          .otherwise(col("CustomerName"))
      )
)

# 4. Create Silver Delta table if it does not exist
DeltaTable.createIfNotExists(spark) \
    .tableName("sales.dbo.sales_silver") \
    .addColumn("SalesOrderNumber", StringType()) \
    .addColumn("SalesOrderLineNumber", IntegerType()) \
    .addColumn("OrderDate", DateType()) \
    .addColumn("CustomerName", StringType()) \
    .addColumn("Email", StringType()) \
    .addColumn("Item", StringType()) \
    .addColumn("Quantity", IntegerType()) \
    .addColumn("UnitPrice", FloatType()) \
    .addColumn("Tax", FloatType()) \
    .addColumn("FileName", StringType()) \
    .addColumn("IsFlagged", BooleanType()) \
    .addColumn("CreatedTS", TimestampType()) \
    .addColumn("ModifiedTS", TimestampType()) \
    .execute()

# 5. Merge/upsert into Silver table
silver_table = DeltaTable.forPath(spark, "Tables/dbo/sales_silver")

silver_table.alias("silver") \
    .merge(
        silver_df.alias("updates"),
        "silver.SalesOrderNumber = updates.SalesOrderNumber "
        "AND silver.OrderDate = updates.OrderDate "
        "AND silver.CustomerName = updates.CustomerName "
        "AND silver.Item = updates.Item"
    ) \
    .whenMatchedUpdate(set={
        "SalesOrderLineNumber": "updates.SalesOrderLineNumber",
        "Email": "updates.Email",
        "Quantity": "updates.Quantity",
        "UnitPrice": "updates.UnitPrice",
        "Tax": "updates.Tax",
        "FileName": "updates.FileName",
        "IsFlagged": "updates.IsFlagged",
        "ModifiedTS": "updates.ModifiedTS"
    }) \
    .whenNotMatchedInsert(values={
        "SalesOrderNumber": "updates.SalesOrderNumber",
        "SalesOrderLineNumber": "updates.SalesOrderLineNumber",
        "OrderDate": "updates.OrderDate",
        "CustomerName": "updates.CustomerName",
        "Email": "updates.Email",
        "Item": "updates.Item",
        "Quantity": "updates.Quantity",
        "UnitPrice": "updates.UnitPrice",
        "Tax": "updates.Tax",
        "FileName": "updates.FileName",
        "IsFlagged": "updates.IsFlagged",
        "CreatedTS": "updates.CreatedTS",
        "ModifiedTS": "updates.ModifiedTS"
    }) \
    .execute()

# 6. Preview result
display(spark.read.table("sales.dbo.sales_silver").limit(10))
