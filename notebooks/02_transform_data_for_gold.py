# Microsoft Fabric Notebook: Transform Data for Gold
# Purpose: Transform the Silver Delta table into a Gold star schema.

from pyspark.sql.types import *
from pyspark.sql.functions import (
    col, dayofmonth, month, year, date_format, split, lit, when,
    monotonically_increasing_id, coalesce, max as spark_max
)
from delta.tables import *

# 1. Load Silver table
sales_df = spark.read.table("sales.dbo.sales_silver")

# 2. Date dimension
DeltaTable.createIfNotExists(spark) \
    .tableName("sales.dbo.dimdate_gold") \
    .addColumn("OrderDate", DateType()) \
    .addColumn("Day", IntegerType()) \
    .addColumn("Month", IntegerType()) \
    .addColumn("Year", IntegerType()) \
    .addColumn("mmmyyyy", StringType()) \
    .addColumn("yyyymm", StringType()) \
    .execute()

dim_date_df = (
    sales_df.dropDuplicates(["OrderDate"])
    .select(
        col("OrderDate"),
        dayofmonth("OrderDate").alias("Day"),
        month("OrderDate").alias("Month"),
        year("OrderDate").alias("Year"),
        date_format(col("OrderDate"), "MMM-yyyy").alias("mmmyyyy"),
        date_format(col("OrderDate"), "yyyyMM").alias("yyyymm")
    )
    .orderBy("OrderDate")
)

DeltaTable.forPath(spark, "Tables/dbo/dimdate_gold").alias("gold") \
    .merge(dim_date_df.alias("updates"), "gold.OrderDate = updates.OrderDate") \
    .whenMatchedUpdate(set={
        "Day": "updates.Day",
        "Month": "updates.Month",
        "Year": "updates.Year",
        "mmmyyyy": "updates.mmmyyyy",
        "yyyymm": "updates.yyyymm"
    }) \
    .whenNotMatchedInsert(values={
        "OrderDate": "updates.OrderDate",
        "Day": "updates.Day",
        "Month": "updates.Month",
        "Year": "updates.Year",
        "mmmyyyy": "updates.mmmyyyy",
        "yyyymm": "updates.yyyymm"
    }) \
    .execute()

# 3. Customer dimension
DeltaTable.createIfNotExists(spark) \
    .tableName("sales.dbo.dimcustomer_gold") \
    .addColumn("CustomerName", StringType()) \
    .addColumn("Email", StringType()) \
    .addColumn("First", StringType()) \
    .addColumn("Last", StringType()) \
    .addColumn("CustomerID", LongType()) \
    .execute()

customer_silver_df = (
    sales_df.dropDuplicates(["CustomerName", "Email"])
    .select(col("CustomerName"), col("Email"))
    .withColumn("First", split(col("CustomerName"), " ").getItem(0))
    .withColumn("Last", split(col("CustomerName"), " ").getItem(1))
)

customer_existing_df = spark.read.table("sales.dbo.dimcustomer_gold")
max_customer_id = customer_existing_df.select(
    coalesce(spark_max(col("CustomerID")), lit(0)).alias("MaxCustomerID")
).first()[0]

customer_new_df = customer_silver_df.join(
    customer_existing_df,
    (customer_silver_df.CustomerName == customer_existing_df.CustomerName) &
    (customer_silver_df.Email == customer_existing_df.Email),
    "left_anti"
).withColumn("CustomerID", monotonically_increasing_id() + max_customer_id + 1)

DeltaTable.forPath(spark, "Tables/dbo/dimcustomer_gold").alias("gold") \
    .merge(customer_new_df.alias("updates"), "gold.CustomerName = updates.CustomerName AND gold.Email = updates.Email") \
    .whenMatchedUpdate(set={
        "First": "updates.First",
        "Last": "updates.Last"
    }) \
    .whenNotMatchedInsert(values={
        "CustomerName": "updates.CustomerName",
        "Email": "updates.Email",
        "First": "updates.First",
        "Last": "updates.Last",
        "CustomerID": "updates.CustomerID"
    }) \
    .execute()

# 4. Product dimension
DeltaTable.createIfNotExists(spark) \
    .tableName("sales.dbo.dimproduct_gold") \
    .addColumn("ItemName", StringType()) \
    .addColumn("ItemID", LongType()) \
    .addColumn("ItemInfo", StringType()) \
    .execute()

product_silver_df = (
    sales_df.dropDuplicates(["Item"])
    .select(col("Item"))
    .withColumn("ItemName", split(col("Item"), ", ").getItem(0))
    .withColumn(
        "ItemInfo",
        when(
            split(col("Item"), ", ").getItem(1).isNull() |
            (split(col("Item"), ", ").getItem(1) == ""),
            lit("")
        ).otherwise(split(col("Item"), ", ").getItem(1))
    )
    .drop("Item")
)

product_existing_df = spark.read.table("sales.dbo.dimproduct_gold")
max_item_id = product_existing_df.select(
    coalesce(spark_max(col("ItemID")), lit(0)).alias("MaxItemID")
).first()[0]

product_new_df = product_silver_df.join(
    product_existing_df,
    (product_silver_df.ItemName == product_existing_df.ItemName) &
    (product_silver_df.ItemInfo == product_existing_df.ItemInfo),
    "left_anti"
).withColumn("ItemID", monotonically_increasing_id() + max_item_id + 1)

DeltaTable.forPath(spark, "Tables/dbo/dimproduct_gold").alias("gold") \
    .merge(product_new_df.alias("updates"), "gold.ItemName = updates.ItemName AND gold.ItemInfo = updates.ItemInfo") \
    .whenMatchedUpdate(set={
        "ItemInfo": "updates.ItemInfo"
    }) \
    .whenNotMatchedInsert(values={
        "ItemName": "updates.ItemName",
        "ItemInfo": "updates.ItemInfo",
        "ItemID": "updates.ItemID"
    }) \
    .execute()

# 5. Fact table
DeltaTable.createIfNotExists(spark) \
    .tableName("sales.dbo.factsales_gold") \
    .addColumn("CustomerID", LongType()) \
    .addColumn("ItemID", LongType()) \
    .addColumn("OrderDate", DateType()) \
    .addColumn("Quantity", IntegerType()) \
    .addColumn("UnitPrice", FloatType()) \
    .addColumn("Tax", FloatType()) \
    .execute()

customer_dim_df = spark.read.table("sales.dbo.dimcustomer_gold")
product_dim_df = spark.read.table("sales.dbo.dimproduct_gold")

sales_enriched_df = (
    sales_df.withColumn("ItemName", split(col("Item"), ", ").getItem(0))
    .withColumn(
        "ItemInfo",
        when(
            split(col("Item"), ", ").getItem(1).isNull() |
            (split(col("Item"), ", ").getItem(1) == ""),
            lit("")
        ).otherwise(split(col("Item"), ", ").getItem(1))
    )
)

fact_sales_df = (
    sales_enriched_df.alias("s")
    .join(customer_dim_df.alias("c"), (col("s.CustomerName") == col("c.CustomerName")) & (col("s.Email") == col("c.Email")), "left")
    .join(product_dim_df.alias("p"), (col("s.ItemName") == col("p.ItemName")) & (col("s.ItemInfo") == col("p.ItemInfo")), "left")
    .select(
        col("c.CustomerID"),
        col("p.ItemID"),
        col("s.OrderDate"),
        col("s.Quantity"),
        col("s.UnitPrice"),
        col("s.Tax")
    )
    .orderBy(col("s.OrderDate"), col("c.CustomerID"), col("p.ItemID"))
)

DeltaTable.forPath(spark, "Tables/dbo/factsales_gold").alias("gold") \
    .merge(
        fact_sales_df.alias("updates"),
        "gold.OrderDate = updates.OrderDate AND gold.CustomerID = updates.CustomerID AND gold.ItemID = updates.ItemID"
    ) \
    .whenMatchedUpdate(set={
        "Quantity": "updates.Quantity",
        "UnitPrice": "updates.UnitPrice",
        "Tax": "updates.Tax"
    }) \
    .whenNotMatchedInsert(values={
        "CustomerID": "updates.CustomerID",
        "ItemID": "updates.ItemID",
        "OrderDate": "updates.OrderDate",
        "Quantity": "updates.Quantity",
        "UnitPrice": "updates.UnitPrice",
        "Tax": "updates.Tax"
    }) \
    .execute()

# 6. Preview fact table
display(spark.read.table("sales.dbo.factsales_gold").limit(10))
