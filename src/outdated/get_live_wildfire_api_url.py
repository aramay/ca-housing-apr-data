import requests

def get_live_wildfire_api_url():
    """
    Queries the California Open Data Portal package API to retrieve 
    the absolute current live ArcGIS GeoService URL for the FHSZ layer.
    """
    package_id = "fire-hazard-severity-zone-viewer1"
    portal_url = f"https://data.ca.gov/api/3/action/package_show?id={package_id}"
    
    try:
        response = requests.get(portal_url, timeout=5)
        data = response.json()
        
        if data.get("success"):
            resources = data["result"]["resources"]
            for resource in resources:
                # Target the Esri GeoService API format link
                if "geoservice" in resource.get("format", "").lower():
                    base_url = resource.get("url")
                    
                    # Normalize endpoint string: ensure it points to the query sub-directory
                    if base_url and not base_url.endswith("/query"):
                        base_url = base_url.rstrip("/") + "/query"
                    return base_url
                    
        return None
    except Exception:
        return None
