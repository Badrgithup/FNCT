import random

SERVICE_TYPES = [
    "SCHOOL",
    "HOSPITAL",
    "SECURITY",
    "TRANSPORT",
    "WATER",
    "ELECTRICITY",
    "ADMINISTRATION"
]

STATUSES = ["ACTIVE", "MAINTENANCE", "INACTIVE"]

# Center of Tunis
BASE_LAT = 36.8065
BASE_LNG = 10.1815

def generate_mock_services_geojson(count: int = 500) -> dict:
    features = []
    for i in range(count):
        # Generate offset around Tunis tightly restricting to Land (West/South)
        lat_offset = random.uniform(-0.06, 0.03) 
        lng_offset = random.uniform(-0.1, 0.04)
        
        service_type = random.choice(SERVICE_TYPES)
        status = random.choices(STATUSES, weights=[0.8, 0.15, 0.05])[0]
        
        feature = {
            "type": "Feature",
            "properties": {
                "id": i + 1000,
                "type": service_type,
                "name": f"Municipal {service_type.capitalize()} - Zone {i+1}",
                "status": status
            },
            "geometry": {
                "type": "Point",
                "coordinates": [BASE_LNG + lng_offset, BASE_LAT + lat_offset] 
            }
        }
        features.append(feature)
        
    return {
        "type": "FeatureCollection",
        "features": features
    }
