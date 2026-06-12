# Role: Expert Python Data Scientist & Systems Engineer

## Context
We are engineering the foundational data ingestion pipeline for the "Real Estate Climate Advisor" portfolio project. This script will pre-process massive California housing statistics before they are formatted for structural metadata injection into a spatial vector store.

## Environment Constraints
- **Python Environment Manager:** uv (Astral)
- **Required Libraries:** pandas, geopandas, shapely, matplotlib, seaborn, openpyxl
- **Output Target:** A local Native Jupyter Notebook file named ca_apr_data_exploration.ipynb

---

## Execution Tasks

### 1. Environment Initialization
- Provide a clear terminal-executable installation block using uv syntax:
  `!uv pip install geopandas shapely matplotlib seaborn openpyxl`

### 2. Data Ingestion Pipeline
- Establish a path check for the local file destination: data/ca_housing_apr.csv
- Implement an explicit FileNotFoundError handling sequence to gracefully exit if the local download path is empty.

### 3. Data Schema Profiling
- Generate profiling steps displaying .shape, schema types via .info(), and null matrices via .isnull().sum()
- Drop entirely empty columns or attributes irrelevant to geographic location scouting.

### 4. Spatial Feature Engineering
- Write a highly optimized, vectorized Pandas operation to sanitize the ZIP Code column.
- Ensure all entries are stripped of floating-point artifacts (e.g., converting 94566.0 to a clean string format) and zero-padded to a strict 5-character layout ("94566").

### 5. Aggregation & Visualization
- Group the target dataframe by Zip Code to calculate housing unit densities.
- Generate high-quality Seaborn charts plotting the distribution variance between Single-Family Homes, Multi-Family Units, and Accessory Dwelling Units (ADUs).

### 6. Downstream Vector DB Formatting
- Transform the final data structures into a clean JSON/CSV summary block, mapping aggregated housing characteristics explicitly against their respective Zip Code keys. This will serve as a metadata filter payload for pgvector or Qdrant.

---

## Coding Style & Generation Constraints
- **Self-Containment:** Write the JSON matrix of the native .ipynb file directly to disk. Do not dump loose code into the active terminal screen.
- **Documentation:** Precede every functional code block cell with an explanatory Markdown cell defining the architectural intent of the code execution.