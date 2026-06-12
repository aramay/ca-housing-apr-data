# Project Brief: California Housing APR Data Exploration

**Date:** June 2026
**Subject:** Overview of the `ca_apr_data_exploration.ipynb` Pipeline

## 1. Project Overview
This notebook serves as the foundational data pipeline for analyzing the **California Annual Progress Report (APR) Housing Dataset (Table A)**. The dataset tracks residential development applications, approvals, and construction progress across all California jurisdictions. 

## 2. Purpose of the Notebook
The primary objective of this notebook is to perform Exploratory Data Analysis (EDA) and transform a massive, messy tabular dataset (over 350,000 records) into a **clean, geospatial feature matrix** (`vstore_payload`). This structured payload is designed to be directly ingested into mapping tools, vector stores, or downstream machine learning models to analyze housing density, affordability trends, and policy impacts.

## 3. Key Processing Steps
We implemented several robust data cleaning and feature extraction steps:
* **Geospatial Conversion:** Filtered out records with missing coordinates and converted the raw tabular data into an active `GeoPandas` GeoDataFrame for spatial querying.
* **Standardized Location Data:** Bypassed messy street address fields in favor of standardizing the `STD_ADDRESS` column, accurately extracting state and 5-digit ZIP codes.
* **Property Classification:** Mapped cryptic database codes into consumer-friendly real estate categories (e.g., classifying "ADU" as Accessory Dwelling Units, and "SFD" as Single-Family Detached).
* **Affordability Aggregation:** Consolidated 10 different granular income columns into a single `TOTAL_AFFORDABLE_UNITS` feature, while preserving the raw deed-restricted (DR) and non-deed-restricted (NDR) income tiers for deep-dive analysis.
* **Policy & Pipeline Tracking:** Extracted critical metadata to track the impact of state legislation, including whether projects utilized **SB 35 Streamlining** or received **Density Bonuses**, as well as the current application status and year.

## 4. Outcomes & Capabilities
The output of this notebook is the `vstore_payload` matrix. With this cleaned dataset, the team can instantly execute queries to answer high-value business and policy questions, such as:
* *Which counties are experiencing the biggest ADU construction booms?*
* *Are developers successfully using SB 35 to bypass local opposition for affordable housing?*
* *Where are the largest multi-family apartment complexes currently pending approval?*
* *Are density bonuses effectively driving the creation of Very Low-Income housing?*

This pipeline provides a reliable, sanitized foundation for all future housing data analytics.
