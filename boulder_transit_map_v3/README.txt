Boulder Public Transit Coverage Map (Leaflet, Esri satellite imagery (light-gray option))
Run: open index.html in a browser (internet required for Leaflet + basemap tiles),
or: python -m http.server 8000  ->  http://localhost:8000
Data: RTD GTFS (rtd-denver.com/files/gtfs/google_transit.zip), feed valid 2026-09-27 to 2027-01-02,
clipped to 39.93-40.12N, 105.38-105.08W. Scripts: build_data.py (GTFS -> GeoJSON), build_coverage.py (400 m stop buffers).
Map reads data/*.js (same content as the .geojson files, so it also works when opened directly from disk).
Note: the RTD feed does not include HOP/CU Boulder campus shuttles.
