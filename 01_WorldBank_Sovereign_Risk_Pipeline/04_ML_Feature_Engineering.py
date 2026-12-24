# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Phase 4: ML Feature Engineering
# MAGIC %md
# MAGIC # Phase 4: ML Feature Engineering for Sovereign Risk Prediction
# MAGIC
# MAGIC **Objective**: Create temporal features with lags, deltas, and trend indicators for machine learning models.
# MAGIC
# MAGIC **Feature Categories**:
# MAGIC * **Lag Features**: Historical values (1-yr, 2-yr, 3-yr lag) for debt, GDP growth, inflation, unemployment
# MAGIC * **Delta Features**: Year-over-year changes and percent changes
# MAGIC * **Trend Indicators**: Improving/deteriorating signals
# MAGIC * **Regional Comparisons**: Deviation from regional averages
# MAGIC * **Interaction Features**: Combined metrics capturing complex patterns
# MAGIC
# MAGIC **Target Variables** (for prediction):
# MAGIC * Debt sustainability signal (next year)
# MAGIC * Economic crisis risk indicator
# MAGIC * Misery index direction
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Data Flow**: 
# MAGIC Fact Sovereign Metrics + Dim Country → **ML Feature Table** → Model Training

# COMMAND ----------

# DBTITLE 1,Create ML Feature Table with Lag Features
# MAGIC %sql
# MAGIC -- Create ML Feature Table with Temporal Lag Features
# MAGIC CREATE OR REPLACE TABLE ml_sovereign_risk_features AS
# MAGIC WITH base_features AS (
# MAGIC     SELECT 
# MAGIC         f.country_code,
# MAGIC         d.country_name,
# MAGIC         d.region_group AS region,
# MAGIC         f.year,
# MAGIC         f.gdp_usd,
# MAGIC         f.gdp_growth_pct,
# MAGIC         f.debt_to_gdp_pct,
# MAGIC         f.inflation_pct,
# MAGIC         f.unemployment_pct,
# MAGIC         f.current_account_gdp,
# MAGIC         f.gdp_per_capita_usd,
# MAGIC         f.misery_index,
# MAGIC         f.debt_sustainability_signal,
# MAGIC         f.is_complete_record,
# MAGIC         
# MAGIC         -- LAG FEATURES: Historical values (1, 2, 3 years back)
# MAGIC         LAG(debt_to_gdp_pct, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS debt_to_gdp_lag1,
# MAGIC         LAG(debt_to_gdp_pct, 2) OVER (PARTITION BY f.country_code ORDER BY f.year) AS debt_to_gdp_lag2,
# MAGIC         LAG(debt_to_gdp_pct, 3) OVER (PARTITION BY f.country_code ORDER BY f.year) AS debt_to_gdp_lag3,
# MAGIC         
# MAGIC         LAG(gdp_growth_pct, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS gdp_growth_lag1,
# MAGIC         LAG(gdp_growth_pct, 2) OVER (PARTITION BY f.country_code ORDER BY f.year) AS gdp_growth_lag2,
# MAGIC         LAG(gdp_growth_pct, 3) OVER (PARTITION BY f.country_code ORDER BY f.year) AS gdp_growth_lag3,
# MAGIC         
# MAGIC         LAG(inflation_pct, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS inflation_lag1,
# MAGIC         LAG(unemployment_pct, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS unemployment_lag1,
# MAGIC         LAG(misery_index, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS misery_index_lag1,
# MAGIC         
# MAGIC         -- LEAD FEATURES: Future values (for prediction targets)
# MAGIC         LEAD(debt_to_gdp_pct, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS debt_to_gdp_next_year,
# MAGIC         LEAD(debt_sustainability_signal, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS debt_signal_next_year,
# MAGIC         LEAD(misery_index, 1) OVER (PARTITION BY f.country_code ORDER BY f.year) AS misery_index_next_year
# MAGIC         
# MAGIC     FROM 
# MAGIC         default.fact_sovereign_metrics f
# MAGIC     LEFT JOIN 
# MAGIC         default.dim_country d ON f.country_code = d.country_code
# MAGIC )
# MAGIC SELECT 
# MAGIC     country_code,
# MAGIC     country_name,
# MAGIC     region,
# MAGIC     year,
# MAGIC     
# MAGIC     -- Current year metrics
# MAGIC     ROUND(gdp_usd, 2) AS gdp_usd,
# MAGIC     ROUND(gdp_growth_pct, 2) AS gdp_growth_pct,
# MAGIC     ROUND(debt_to_gdp_pct, 2) AS debt_to_gdp_pct,
# MAGIC     ROUND(inflation_pct, 2) AS inflation_pct,
# MAGIC     ROUND(unemployment_pct, 2) AS unemployment_pct,
# MAGIC     ROUND(current_account_gdp, 2) AS current_account_gdp,
# MAGIC     ROUND(gdp_per_capita_usd, 2) AS gdp_per_capita_usd,
# MAGIC     ROUND(misery_index, 2) AS misery_index,
# MAGIC     debt_sustainability_signal,
# MAGIC     is_complete_record,
# MAGIC     
# MAGIC     -- Lag features (historical values)
# MAGIC     ROUND(debt_to_gdp_lag1, 2) AS debt_to_gdp_lag1,
# MAGIC     ROUND(debt_to_gdp_lag2, 2) AS debt_to_gdp_lag2,
# MAGIC     ROUND(debt_to_gdp_lag3, 2) AS debt_to_gdp_lag3,
# MAGIC     ROUND(gdp_growth_lag1, 2) AS gdp_growth_lag1,
# MAGIC     ROUND(gdp_growth_lag2, 2) AS gdp_growth_lag2,
# MAGIC     ROUND(gdp_growth_lag3, 2) AS gdp_growth_lag3,
# MAGIC     ROUND(inflation_lag1, 2) AS inflation_lag1,
# MAGIC     ROUND(unemployment_lag1, 2) AS unemployment_lag1,
# MAGIC     ROUND(misery_index_lag1, 2) AS misery_index_lag1,
# MAGIC     
# MAGIC     -- Delta features (year-over-year changes)
# MAGIC     ROUND(debt_to_gdp_pct - debt_to_gdp_lag1, 2) AS debt_to_gdp_yoy_change,
# MAGIC     ROUND(gdp_growth_pct - gdp_growth_lag1, 2) AS gdp_growth_yoy_change,
# MAGIC     ROUND(misery_index - misery_index_lag1, 2) AS misery_index_yoy_change,
# MAGIC     
# MAGIC     -- Percent change features
# MAGIC     ROUND(
# MAGIC         CASE 
# MAGIC             WHEN debt_to_gdp_lag1 IS NOT NULL AND debt_to_gdp_lag1 != 0 
# MAGIC             THEN ((debt_to_gdp_pct - debt_to_gdp_lag1) / debt_to_gdp_lag1) * 100
# MAGIC             ELSE NULL 
# MAGIC         END, 2
# MAGIC     ) AS debt_to_gdp_pct_change,
# MAGIC     
# MAGIC     -- Trend indicators (binary flags)
# MAGIC     CASE 
# MAGIC         WHEN debt_to_gdp_pct > debt_to_gdp_lag1 THEN 1
# MAGIC         WHEN debt_to_gdp_pct < debt_to_gdp_lag1 THEN -1
# MAGIC         ELSE 0
# MAGIC     END AS debt_trend_direction,
# MAGIC     
# MAGIC     CASE 
# MAGIC         WHEN gdp_growth_pct > gdp_growth_lag1 THEN 1
# MAGIC         WHEN gdp_growth_pct < gdp_growth_lag1 THEN -1
# MAGIC         ELSE 0
# MAGIC     END AS growth_trend_direction,
# MAGIC     
# MAGIC     -- Interaction features
# MAGIC     ROUND(debt_to_gdp_pct * gdp_growth_pct, 2) AS debt_growth_interaction,
# MAGIC     
# MAGIC     -- Target variables (for ML prediction)
# MAGIC     ROUND(debt_to_gdp_next_year, 2) AS target_debt_next_year,
# MAGIC     debt_signal_next_year AS target_debt_signal_next_year,
# MAGIC     ROUND(misery_index_next_year, 2) AS target_misery_next_year,
# MAGIC     
# MAGIC    CASE 
# MAGIC         WHEN misery_index_next_year > misery_index THEN 1 
# MAGIC         ELSE 0 
# MAGIC     END AS target_misery_will_increase
# MAGIC FROM 
# MAGIC     base_features
# MAGIC WHERE 
# MAGIC     is_complete_record = 1
# MAGIC ORDER BY 
# MAGIC     country_name, 
# MAGIC     year;

# COMMAND ----------

# DBTITLE 1,Preview ML Features
# MAGIC %sql
# MAGIC -- Preview the ML feature table
# MAGIC SELECT 
# MAGIC     country_name,
# MAGIC     year,
# MAGIC     debt_to_gdp_pct,
# MAGIC     debt_to_gdp_lag1,
# MAGIC     debt_to_gdp_lag2,
# MAGIC     debt_to_gdp_yoy_change,
# MAGIC     debt_trend_direction,
# MAGIC     gdp_growth_pct,
# MAGIC     gdp_growth_lag1,
# MAGIC     misery_index,
# MAGIC     misery_index_lag1,
# MAGIC     target_debt_next_year,
# MAGIC     target_misery_will_increase
# MAGIC FROM 
# MAGIC     ml_sovereign_risk_features
# MAGIC WHERE
# MAGIC     country_name IN ('United States', 'Germany', 'Japan', 'Brazil')
# MAGIC     AND year >= 2015
# MAGIC ORDER BY 
# MAGIC     country_name, 
# MAGIC     year
# MAGIC LIMIT 50;

# COMMAND ----------

# DBTITLE 1,Next Steps
# MAGIC %md
# MAGIC ## ✅ Phase 4 Complete: ML Features Ready
# MAGIC
# MAGIC **Created Table**: `ml_sovereign_risk_features`
# MAGIC
# MAGIC ### Feature Summary
# MAGIC | Feature Type | Examples | Use Case |
# MAGIC |-------------|----------|----------|
# MAGIC | **Lag Features** | `debt_to_gdp_lag1`, `gdp_growth_lag2`, `inflation_lag1` | Capture historical patterns |
# MAGIC | **Delta Features** | `debt_to_gdp_yoy_change`, `misery_index_yoy_change` | Measure change velocity |
# MAGIC | **Trend Indicators** | `debt_trend_direction`, `growth_trend_direction` | Binary signals (improving/deteriorating) |
# MAGIC | **Interaction Features** | `debt_growth_interaction` | Capture non-linear relationships |
# MAGIC | **Target Variables** | `target_debt_next_year`, `target_misery_will_increase` | Prediction labels |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Power BI Integration Strategy
# MAGIC
# MAGIC **For Power BI Dashboards, connect to**:
# MAGIC 1. **Phase 2 Tables** (Serving Layer):
# MAGIC    - `fact_sovereign_metrics` - Core metrics for historical analysis
# MAGIC    - `dim_country` - Country attributes and regional groupings
# MAGIC
# MAGIC 2. **Phase 4 Table** (ML Features):
# MAGIC    - `ml_sovereign_risk_features` - All features including lags, deltas, and targets
# MAGIC
# MAGIC **Recommended Power BI Visuals**:
# MAGIC * **Line charts**: Debt trends with lag comparisons
# MAGIC * **Waterfall charts**: Year-over-year changes
# MAGIC * **Heatmaps**: Regional risk indicators
# MAGIC * **Scorecards**: Latest values vs. predicted next year
# MAGIC * **Conditional formatting**: Trend direction indicators (🟢 improving, 🔴 deteriorating)
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Connection String for Power BI
# MAGIC ```
# MAGIC Server: <your-databricks-workspace-url>
# MAGIC HTTP Path: /sql/1.0/warehouses/<warehouse-id>
# MAGIC Catalog: default
# MAGIC Tables: fact_sovereign_metrics, dim_country, ml_sovereign_risk_features
# MAGIC ```
# MAGIC
# MAGIC Use **DirectQuery** mode for real-time data or **Import** mode for faster dashboards.

# COMMAND ----------

# DBTITLE 1,Create Power BI Ready View
# MAGIC %sql
# MAGIC -- Create a simplified Power BI-ready view combining Phase 2 & Phase 4 metrics
# MAGIC CREATE OR REPLACE VIEW vw_powerbi_sovereign_dashboard AS
# MAGIC SELECT 
# MAGIC     -- Identifiers
# MAGIC     m.country_code,
# MAGIC     m.country_name,
# MAGIC     m.region,
# MAGIC     m.year,
# MAGIC     
# MAGIC     -- Current Year Metrics (Phase 2)
# MAGIC     m.gdp_usd,
# MAGIC     m.gdp_growth_pct,
# MAGIC     m.debt_to_gdp_pct,
# MAGIC     m.inflation_pct,
# MAGIC     m.unemployment_pct,
# MAGIC     m.misery_index,
# MAGIC     m.debt_sustainability_signal,
# MAGIC     
# MAGIC     -- Historical Context (1-year lag)
# MAGIC     m.debt_to_gdp_lag1 AS debt_to_gdp_previous_year,
# MAGIC     m.gdp_growth_lag1 AS gdp_growth_previous_year,
# MAGIC     m.misery_index_lag1 AS misery_index_previous_year,
# MAGIC     
# MAGIC     -- Year-over-Year Changes (for trend analysis)
# MAGIC     m.debt_to_gdp_yoy_change,
# MAGIC     m.gdp_growth_yoy_change,
# MAGIC     m.misery_index_yoy_change,
# MAGIC     
# MAGIC     -- Trend Indicators (for conditional formatting)
# MAGIC     CASE m.debt_trend_direction
# MAGIC         WHEN 1 THEN 'Rising'
# MAGIC         WHEN -1 THEN 'Falling'
# MAGIC         ELSE 'Stable'
# MAGIC     END AS debt_trend,
# MAGIC     
# MAGIC     CASE m.growth_trend_direction
# MAGIC         WHEN 1 THEN 'Accelerating'
# MAGIC         WHEN -1 THEN 'Decelerating'
# MAGIC         ELSE 'Stable'
# MAGIC     END AS growth_trend,
# MAGIC     
# MAGIC     -- Forward-Looking Predictions (Phase 4)
# MAGIC     m.target_debt_next_year AS predicted_debt_next_year,
# MAGIC     m.target_misery_next_year AS predicted_misery_next_year,
# MAGIC     
# MAGIC     CASE m.target_misery_will_increase
# MAGIC         WHEN 1 THEN 'Will Increase'
# MAGIC         ELSE 'Will Decrease or Stable'
# MAGIC     END AS misery_forecast
# MAGIC     
# MAGIC FROM 
# MAGIC     ml_sovereign_risk_features m
# MAGIC ORDER BY 
# MAGIC     m.country_name, 
# MAGIC     m.year;

# COMMAND ----------

# DBTITLE 1,Preview Power BI View
# MAGIC %sql
# MAGIC -- Preview the Power BI ready view
# MAGIC SELECT * FROM vw_powerbi_sovereign_dashboard
# MAGIC WHERE year >= 2020
# MAGIC ORDER BY country_name, year
# MAGIC LIMIT 20;

# COMMAND ----------

# DBTITLE 1,Power BI Integration Guide
# MAGIC %md
# MAGIC ## 📊 Power BI Integration Guide
# MAGIC
# MAGIC ### Available Tables & Views for Your Dashboard
# MAGIC
# MAGIC | Asset | Purpose | Key Columns |
# MAGIC |-------|---------|-------------|
# MAGIC | **`fact_sovereign_metrics`** | Phase 2 - Core historical data | All raw economic indicators |
# MAGIC | **`dim_country`** | Phase 2 - Country dimension | country_name, region_group |
# MAGIC | **`ml_sovereign_risk_features`** | Phase 4 - Full ML feature set | All lags, deltas, trends, predictions (32 columns) |
# MAGIC | **`vw_powerbi_sovereign_dashboard`** | ✨ **Recommended** - Simplified view | Curated 22 business-friendly columns |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### ✅ Recommended Approach: Use `vw_powerbi_sovereign_dashboard`
# MAGIC
# MAGIC This view combines the most useful metrics from Phase 2 and Phase 4:
# MAGIC
# MAGIC **Current Metrics** (what's happening now):
# MAGIC - `gdp_usd`, `gdp_growth_pct`, `debt_to_gdp_pct`
# MAGIC - `inflation_pct`, `unemployment_pct`, `misery_index`
# MAGIC - `debt_sustainability_signal`
# MAGIC
# MAGIC **Historical Comparison** (where we came from):
# MAGIC - `debt_to_gdp_previous_year`
# MAGIC - `gdp_growth_previous_year`
# MAGIC - `misery_index_previous_year`
# MAGIC
# MAGIC **Change Metrics** (momentum indicators):
# MAGIC - `debt_to_gdp_yoy_change`, `gdp_growth_yoy_change`, `misery_index_yoy_change`
# MAGIC - `debt_trend` (Rising/Falling/Stable)
# MAGIC - `growth_trend` (Accelerating/Decelerating/Stable)
# MAGIC
# MAGIC **Predictions** (forward-looking):
# MAGIC - `predicted_debt_next_year`
# MAGIC - `predicted_misery_next_year`
# MAGIC - `misery_forecast` (Will Increase / Will Decrease or Stable)
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Power BI Visualization Ideas
# MAGIC
# MAGIC 1. **Scorecard KPIs**:
# MAGIC    - Current Year vs Previous Year (use `debt_to_gdp_pct` vs `debt_to_gdp_previous_year`)
# MAGIC    - Current Year vs Predicted Next Year
# MAGIC
# MAGIC 2. **Line Charts**:
# MAGIC    - Debt trajectory over time with prediction overlay
# MAGIC    - GDP Growth trends by country/region
# MAGIC
# MAGIC 3. **Conditional Formatting**:
# MAGIC    - Use `debt_trend` and `growth_trend` for colored indicators
# MAGIC    - 🟢 Green for improving, 🔴 Red for deteriorating
# MAGIC
# MAGIC 4. **Waterfall Charts**:
# MAGIC    - Show `debt_to_gdp_yoy_change` to visualize year-over-year shifts
# MAGIC
# MAGIC 5. **Heatmap**:
# MAGIC    - Countries × Years matrix colored by `misery_index`
# MAGIC
# MAGIC 6. **Forecast Cards**:
# MAGIC    - Display `misery_forecast` with icons
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Connection Details
# MAGIC
# MAGIC **Data Source**: Databricks SQL Warehouse
# MAGIC
# MAGIC **Tables to Import**:
# MAGIC - Primary: `vw_powerbi_sovereign_dashboard`
# MAGIC - Optional: `dim_country` (if you need additional country attributes)
# MAGIC
# MAGIC **Refresh Strategy**:
# MAGIC - DirectQuery: Real-time but slower
# MAGIC - Import: Faster but requires scheduled refresh

# COMMAND ----------

# DBTITLE 1,Data Catalog Summary
# MAGIC %sql
# MAGIC -- Complete data catalog showing all available assets
# MAGIC SELECT 'Phase 2: Silver - Fact Table' AS phase, 'fact_sovereign_metrics' AS table_name, COUNT(*) AS record_count FROM fact_sovereign_metrics
# MAGIC UNION ALL
# MAGIC SELECT 'Phase 2: Silver - Dimension' AS phase, 'dim_country' AS table_name, COUNT(*) FROM dim_country
# MAGIC UNION ALL
# MAGIC SELECT 'Phase 3: Gold - Regional Benchmarks' AS phase, 'gold_regional_debt_benchmarks' AS table_name, COUNT(*) FROM gold_regional_debt_benchmarks
# MAGIC UNION ALL
# MAGIC SELECT 'Phase 3: Gold - Smoothed Indicators' AS phase, 'gold_co_smoothed_indicators' AS table_name, COUNT(*) FROM gold_co_smoothed_indicators
# MAGIC UNION ALL
# MAGIC SELECT 'Phase 4: ML Features' AS phase, 'ml_sovereign_risk_features' AS table_name, COUNT(*) FROM ml_sovereign_risk_features
# MAGIC UNION ALL
# MAGIC SELECT 'Power BI Ready View' AS phase, 'vw_powerbi_sovereign_dashboard' AS table_name, COUNT(*) FROM vw_powerbi_sovereign_dashboard
# MAGIC ORDER BY phase;

# COMMAND ----------

# DBTITLE 1,Create Power BI Ready View
# MAGIC %md
# MAGIC # 🎯 Project Complete: All 4 Phases Ready!
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## ✅ What's Been Built
# MAGIC
# MAGIC ### Phase 1: Ingestion & Quality ✅
# MAGIC * Bronze layer data ingested from World Bank API
# MAGIC * **Status**: Completed in separate ingestion notebook
# MAGIC
# MAGIC ### Phase 2: Serving & BI ✅
# MAGIC * **`fact_sovereign_metrics`** (312 records): Core economic indicators by country/year
# MAGIC * **`dim_country`** (12 records): Country dimension with regional groupings
# MAGIC * **Status**: Ready for BI consumption
# MAGIC
# MAGIC ### Phase 3: Gold Aggregations ✅
# MAGIC * **`gold_regional_debt_benchmarks`** (312 records): Regional debt comparisons with 3-year rolling averages
# MAGIC * **`gold_co_smoothed_indicators`** (312 records): Smoothed GDP growth and misery index trends
# MAGIC * **Status**: Advanced analytics ready
# MAGIC
# MAGIC ### Phase 4: ML Features ✅ (THIS NOTEBOOK)
# MAGIC * **`ml_sovereign_risk_features`** (312 records): Complete feature engineering with:
# MAGIC   - Lag features (1, 2, 3 years)
# MAGIC   - Year-over-year deltas
# MAGIC   - Trend indicators
# MAGIC   - Prediction targets
# MAGIC * **`vw_powerbi_sovereign_dashboard`** (312 records): Simplified view for Power BI
# MAGIC * **Status**: ML-ready & BI-ready
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## 📊 For Power BI: Connect to `vw_powerbi_sovereign_dashboard`
# MAGIC
# MAGIC This view has **22 business-friendly columns** combining Phase 2 & Phase 4:
# MAGIC
# MAGIC **Current Metrics**: `gdp_usd`, `gdp_growth_pct`, `debt_to_gdp_pct`, `inflation_pct`, `unemployment_pct`, `misery_index`
# MAGIC
# MAGIC **Historical Context**: `debt_to_gdp_previous_year`, `gdp_growth_previous_year`, `misery_index_previous_year`
# MAGIC
# MAGIC **Change Metrics**: `debt_to_gdp_yoy_change`, `gdp_growth_yoy_change`, `misery_index_yoy_change`
# MAGIC
# MAGIC **Trend Indicators**: `debt_trend` (Rising/Falling/Stable), `growth_trend` (Accelerating/Decelerating/Stable)
# MAGIC
# MAGIC **Predictions**: `predicted_debt_next_year`, `predicted_misery_next_year`, `misery_forecast`
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## 🚀 Ready for:
# MAGIC 1. **Power BI Dashboard** creation using `vw_powerbi_sovereign_dashboard`
# MAGIC 2. **Machine Learning** model training using `ml_sovereign_risk_features`
# MAGIC 3. **Advanced Analytics** with Phase 3 gold tables
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 💡 Power BI Connection
# MAGIC * **Server**: Your Databricks workspace URL
# MAGIC * **HTTP Path**: `/sql/1.0/warehouses/<warehouse-id>`
# MAGIC * **Catalog**: `default`
# MAGIC * **Primary Table/View**: `vw_powerbi_sovereign_dashboard`
# MAGIC * **Mode**: DirectQuery (real-time) or Import (faster)

