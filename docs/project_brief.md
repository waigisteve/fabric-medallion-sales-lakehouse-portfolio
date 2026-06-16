# Project Brief: Microsoft Fabric Sales Lakehouse Medallion Architecture

## Problem
Sales order data is delivered as raw yearly CSV files. The data must be made reliable, queryable, and report-ready for analytics teams.

## Action
Implemented a Microsoft Fabric Lakehouse using a medallion architecture:

1. Loaded raw CSV files into OneLake Bronze storage.
2. Used PySpark to enforce schema and clean data into a Silver Delta table.
3. Used Delta Lake merge operations for incremental upserts.
4. Modeled the Gold layer as a star schema with date, customer, product, and sales fact tables.
5. Validated outputs using the SQL analytics endpoint.
6. Prepared the model for Power BI semantic modeling.

## Result
Created an end-to-end Microsoft Fabric data engineering project that demonstrates cloud lakehouse ingestion, transformation, Delta upserts, SQL validation, and semantic-model-ready star schema design.

## Skills Demonstrated

- Microsoft Fabric Lakehouse
- OneLake
- PySpark
- Delta Lake
- SQL Analytics Endpoint
- Star Schema Modeling
- Bronze/Silver/Gold Medallion Architecture
- Data Quality and Lineage
- Semantic Model Preparation
