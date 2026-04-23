import requests
import polyline

def get_safe_route(start_lat, start_lng, end_lat, end_lng):
    # Call OSRM public API
    url = f"http://router.project-osrm.org/route/v1/driving/{start_lng},{start_lat};{end_lng},{end_lat}?overview=full"
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data["code"] == "Ok":
            encoded_polyline = data["routes"][0]["geometry"]
            coordinates = polyline.decode(encoded_polyline)
            # polyline returns (lat, lon), pydeck path layer expects [lon, lat]
            path = [[lon, lat] for lat, lon in coordinates]
            return path
        return None
    except Exception as e:
        print(f"Routing Error: {e}")
        return None
