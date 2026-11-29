import json
from shapely.geometry import Point, mapping
from shapely.ops import unary_union, transform
from pyproj import Transformer
st=json.load(open('data/stops.geojson'))
to_m=Transformer.from_crs(4326,32613,always_xy=True).transform
to_ll=Transformer.from_crs(32613,4326,always_xy=True).transform
u=unary_union([transform(to_m,Point(f['geometry']['coordinates'])).buffer(400,resolution=8) for f in st['features']]).simplify(8)
area=u.area/1e6
g=mapping(transform(to_ll,u))
def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0],(list,tuple)) else [round(c[0],5),round(c[1],5)]
g={"type":g["type"],"coordinates":rnd(g["coordinates"])}
fc={"type":"FeatureCollection","features":[{"type":"Feature","geometry":g,"properties":{"area_km2":round(area,1)}}]}
json.dump(fc,open('data/coverage.geojson','w'),separators=(',',':'))
open('data/coverage.js','w').write('window.COVERAGE='+json.dumps(fc,separators=(',',':'))+';')
print(round(area,1),'km2')
