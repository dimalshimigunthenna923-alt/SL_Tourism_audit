import json
import requests

MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

# සංචාරක ස්ථාන, දර්ශන තල, කෞතුකාගාර සහ දියඇලි ගන්න query එක
QUERY = """
[out:json][timeout:60];
area["name"="Sri Lanka"]["admin_level"="2"]->.searchArea;
(
  node["tourism"~"attraction|viewpoint|museum|waterfall"](area.searchArea);
  way["tourism"~"attraction|viewpoint|museum|waterfall"](area.searchArea);
);
out center tags;
"""

REQUIRED_TAGS = [
    "name:en",
    "name:si",
    "name:ta",
    "opening_hours",
    "fee",
]

def fetch_osm_data():
    for url in MIRRORS:
        try:
            print(f"Trying: {url}")
            resp = requests.post(url, data={"data": QUERY}, timeout=70)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"Failed ({url}): {e}")
    raise RuntimeError("All Overpass mirrors failed. Try again later.")

data = fetch_osm_data()
places = []

for el in data.get("elements", []):
    tags = el.get("tags", {})
    lat = el.get("lat") or el.get("center", {}).get("lat")
    lon = el.get("lon") or el.get("center", {}).get("lon")
    if lat is None or lon is None:
        continue

    missing = [t for t in REQUIRED_TAGS if t not in tags]
    score = int(((len(REQUIRED_TAGS) - len(missing)) / len(REQUIRED_TAGS)) * 100)

    places.append({
        "id": el["id"],
        "osm_type": el["type"],
        "name": tags.get("name", "Unnamed Tourist Place"),
        "category": tags.get("tourism", "attraction"),
        "lat": lat,
        "lon": lon,
        "score": score,
        "missing_tags": missing,
    })

with open("tourism_places.json", "w", encoding="utf-8") as f:
    json.dump(places, f, ensure_ascii=False, indent=2)

print(f"Done! Saved {len(places)} tourist places to tourism_places.json")