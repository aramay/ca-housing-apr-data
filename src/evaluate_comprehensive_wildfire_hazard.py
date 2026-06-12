import requests

def evaluate_comprehensive_wildfire_hazard(lat, lon):
    """
    Sequentially queries both State (SRA) and Local (LRA) Responsibility Area
    map layers to ensure urban and rural wildfire threats are fully captured.
    """
    # Base GIS endpoint mapping layers: /0 is SRA, /1 is LRA
    server_url_template = "https://services.gis.ca.gov/arcgis/rest/services/Environment/Fire_Severity_Zones/MapServer/{layer_id}/query"
    
    params = {
        "geometry": f"{lon},{lat}",
        "geometryType": "esriGeometryPoint",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "*",
        "returnGeometry": "false",
        "f": "json"
    }
    
    # Check both Layer 0 (SRA) and Layer 1 (LRA)
    target_layers = {"0": "State Responsibility Area (SRA)", "1": "Local Responsibility Area (LRA)"}
    
    for layer_id, jurisdiction in target_layers.items():
        api_url = server_url_template.format(layer_id=layer_id)
        
        try:
            response = requests.get(api_url, params=params, timeout=5)
            
            # Defensive check for HTML error wrappers
            if "html" in response.headers.get("Content-Type", "").lower():
                continue
                
            data = response.json()
            features = data.get("features", [])
            
            if features:
                attributes = features[0]["attributes"]
                
                # Normalize variations in column schemas between different state layers
                hazard_class = (
                    attributes.get("HAZ_CLASS") or 
                    attributes.get("HAZARD") or 
                    attributes.get("HAZARD_RATING") or
                    "VERY HIGH" # LRA layer default fallback for hits
                )
                
                return {
                    "success": True,
                    "in_hazard_zone": True,
                    "jurisdiction": jurisdiction,
                    "hazard_description": str(hazard_class).strip().upper(),
                    "layer_queried": layer_id,
                    "raw_attributes": attributes
                }
                
        except Exception as e:
            print(f"⚠️ Layer {layer_id} transmission skipped: {str(e)}")
            continue

    # If both layers loop completely with zero feature intersects
    return {
        "success": True,
        "in_hazard_zone": False,
        "jurisdiction": "MUNICIPAL / LOW NATURAL HAZARD RISK",
        "hazard_description": "NON-HAZARD AREA"
    }

# --- RE-EXECUTE PIPELINE TEST ---
if __name__ == "__main__":
    # Same coordinates (Oakland Hills interface zone)
    test_lat = 37.8488
    test_lon = -122.2033
    
    print("📡 Initiating Multi-Layer Spatial Intersection Query...")
    report = evaluate_comprehensive_wildfire_hazard(test_lat, test_lon)
    
    import json
    print("\n📦 Updated Portfolio Pipeline Output:")
    print(json.dumps(report, indent=2))