# Example EDA Queries for `vstore_payload`

Here are some queries you can run in your notebook later to analyze the cleaned geospatial dataset.

### 1. The ADU Boom
**Query:** *"Which counties approved the most Accessory Dwelling Units (ADUs) last year?"*
```python
(vstore_payload[
    (vstore_payload['property_style'] == 'Accessory Dwelling Unit (ADU)') & 
    (vstore_payload['APPLICATION_STATUS'] == 'Approved')
]
.groupby('CNTY_NAME')['TOT_APPROVED_UNITS']
.sum()
.sort_values(ascending=False)
.head(10))
```

### 2. Streamlining & Affordability
**Query:** *"When developers use the 'SB 35' streamlining law, are they actually building affordable housing?"*
```python
vstore_payload.groupby('APP_SUBMITTED_SB35')['TOTAL_AFFORDABLE_UNITS'].mean()
```

### 3. Finding the Mega-Projects
**Query:** *"Where are the top 5 largest apartment complexes currently pending approval?"*
```python
(vstore_payload[
    (vstore_payload['property_style'] == '5+ Unit Apartment/Condo') & 
    (vstore_payload['APPLICATION_STATUS'] == 'Pending')
]
.sort_values(by='TOT_PROPOSED_UNITS', ascending=False)
[['CNTY_NAME', 'JURIS_NAME', 'STREET_ADDRESS', 'TOT_PROPOSED_UNITS']]
.head(5))
```

### 4. The Impact of Density Bonuses
**Query:** *"Do projects that receive a Density Bonus build more deed-restricted Very Low-Income housing?"*
```python
(vstore_payload[vstore_payload['DENSITY_BONUS_APPROVED'] == 'Yes']
 ['VLOW_INCOME_DR'].sum() 
 / 
 vstore_payload[vstore_payload['DENSITY_BONUS_APPROVED'] == 'No']
 ['VLOW_INCOME_DR'].sum())
```
