// Every shop, restaurant, café and similar POI in the first area (Shinjuku Station, about 3.4 x 2.8 km),
// with all their tags (name, name:ja, brand, shop, amenity, cuisine, opening_hours, level, addr:*).
// Run at home:  curl -s --data-binary @shinjuku_shops.overpassql https://overpass-api.de/api/interpreter > shinjuku_shops.json
// Data © OpenStreetMap contributors, ODbL. The output is a derived database: keep it under ODbL, credit OSM.
[out:json][timeout:180];
(
  nwr["shop"](35.6770,139.6820,35.7020,139.7190);
  nwr["amenity"~"^(restaurant|cafe|fast_food|bar|pub|izakaya|food_court|ice_cream|pharmacy|bank|post_office|karaoke_box|cinema|theatre)$"](35.6770,139.6820,35.7020,139.7190);
  nwr["tourism"~"^(hotel|hostel|museum|attraction|viewpoint)$"](35.6770,139.6820,35.7020,139.7190);
  nwr["amenity"="place_of_worship"](35.6770,139.6820,35.7020,139.7190);
);
out tags center;
