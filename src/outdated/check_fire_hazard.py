import requests

def check_wildfire_hazard_v2(lat, lon):
    """
    Queries the stable, centralized California State Enterprise GIS cluster
    to see if a specific latitude/longitude intersects a Fire Hazard Severity Zone.
    """
    # Permanent, production-grade state-hosted environment map server
    # Layer 0 represents the State Responsibility Area (SRA) hazard matrix
    base_url = "https://services.gis.ca.gov/arcgis/rest/services/Environment/Fire_Severity_Zones/MapServer/0/query"
    
    params = {
        "geometry": f"{lon},{lat}",       # Format: Longitude, Latitude
        "geometryType": "esriGeometryPoint",
        "inSR": "4326",                   # Explicitly inform server coordinates are standard GPS (WGS84)
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "*",                 # Pull all fields to inspect attributes safely
        "returnGeometry": "false",
        "f": "json"                       # Request strict JSON serialization
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        
        # --- DEFENSIVE CONTENT TYPE VERIFICATION TRAP ---
        content_type = response.headers.get("Content-Type", "")
        if "html" in content_type.lower() or response.text.strip().startswith("<!DOCTYPE"):
            return {
                "success": False,
                "error": "Server returned HTML instead of JSON.",
                "status_code": response.status_code,
                "snippet": response.text[:200]  # Show the top of the page for debugging
            }
            
        data = response.json()
        
        # Check if any error code is embedded inside the JSON response
        if "error" in data:
            return {
                "success": False,
                "error": f"ArcGIS Server Error: {data['error'].get('message')}"
            }
            
        # Parse matching polygon features intersecting the property point
        features = data.get("features", [])
        if features:
            attributes = features[0]["attributes"]
            return {
                "success": True,
                "in_hazard_zone": True,
                # Dynamic mapping of attributes from the state enterprise schema
                "hazard_description": attributes.get("HAZ_CLASS") or attributes.get("HAZARD") or "RISK ZONE PRESENT",
                "raw_attributes": attributes
            }
        else:
            return {
                "success": True,
                "in_hazard_zone": False,
                "hazard_description": "NON-HAZARD AREA / LOCAL RESPONSIBILITY"
            }
            
    except Exception as e:
        return {"success": False, "error": f"Network transmission failed: {str(e)}"}


# --- EXECUTE DEFENSIBLY ---
if __name__ == "__main__":
    # Test point: Coordinates located inside a wildfire danger interface zone
    test_lat = 37.8488
    test_lon = -122.2033
    
    print("📡 Querying California Enterprise GIS Server...")
    report = check_wildfire_hazard_v2(test_lat, test_lon)
    
    print("\n📦 Pipeline Assessment Data:")
    import json
    print(json.dumps(report, indent=2))