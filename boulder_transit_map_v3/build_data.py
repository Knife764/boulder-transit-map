import pandas as pd, json, os
S, N, W, E = 39.93, 40.12, -105.38, -105.08
g = 'gtfs/'
stops = pd.read_csv(g+'stops.txt', dtype=str)
stops['lat']=stops.stop_lat.astype(float); stops['lon']=stops.stop_lon.astype(float)
stops = stops[(stops.lat.between(S,N))&(stops.lon.between(W,E))&(stops.location_type.fillna('0')=='0')]
ids = set(stops.stop_id)
st = pd.read_csv(g+'stop_times.txt', usecols=['trip_id','stop_id'], dtype=str)
st = st[st.stop_id.isin(ids)]
trips = pd.read_csv(g+'trips.txt', dtype=str, usecols=['route_id','trip_id','shape_id','trip_headsign'])
st = st.merge(trips, on='trip_id')
routes = pd.read_csv(g+'routes.txt', dtype=str).fillna('')
used = set(st.route_id)
routes = routes[routes.route_id.isin(used)]
print(len(stops),'stops;',len(routes),'routes'); print(routes[['route_short_name','route_long_name','route_type','route_color']].to_string())
# stop -> routes + trips count (service frequency proxy)
sr = st.groupby('stop_id').agg(routes=('route_id',lambda x: sorted(set(x))), n=('trip_id','nunique'))
names = dict(zip(routes.route_id, routes.route_short_name))
sf=[]
for _,r in stops.iterrows():
    if r.stop_id not in sr.index: continue
    x=sr.loc[r.stop_id]
    sf.append({"type":"Feature","geometry":{"type":"Point","coordinates":[round(r.lon,5),round(r.lat,5)]},
      "properties":{"name":r.stop_name,"routes":", ".join(sorted({names[i] for i in x.routes}, key=lambda s:(len(s),s))),"trips":int(x.n),"wheelchair":r.wheelchair_boarding}})
os.makedirs('out/data',exist_ok=True)
json.dump({"type":"FeatureCollection","features":sf},open('out/data/stops.geojson','w'),separators=(',',':'))
# shapes: pick most-used shape per route, clip to bbox
sh = pd.read_csv(g+'shapes.txt', dtype={'shape_id':str})
shp = trips[trips.route_id.isin(routes.route_id)].groupby(['route_id','shape_id']).size().reset_index(name='c')
shp = shp.sort_values('c',ascending=False)
lf=[]
for _,r in routes.iterrows():
    for sid in shp[shp.route_id==r.route_id].shape_id.head(2):
        p = sh[sh.shape_id==sid].sort_values('shape_pt_sequence')
        pts=[(round(a,5),round(b,5)) for a,b in zip(p.shape_pt_lon,p.shape_pt_lat) if W-0.02<=a<=E+0.02 and S-0.02<=b<=N+0.02]
        if len(pts)<2: continue
        lf.append({"type":"Feature","geometry":{"type":"LineString","coordinates":[list(t) for t in pts]},
          "properties":{"route":r.route_short_name,"name":r.route_long_name,"type":int(r.route_type),"color":"#"+(r.route_color or "666666")}})
json.dump({"type":"FeatureCollection","features":lf},open('out/data/routes.geojson','w'),separators=(',',':'))
print(len(sf),'stop feats',len(lf),'line feats')
