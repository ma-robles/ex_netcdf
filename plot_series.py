'''
Grafica datos de salidas del WRF vs RUOA
Incluye los 4 nodos más cercanos al punto de interés y la interpolación
Al llamar el script se recibe como parámetros el nombre del archivo netcdf y el CSV con los datos de la RUOA (en ese orden)
'''
from netCDF4 import Dataset
from matplotlib import pyplot as plt
import cartopy.crs as ccrs
from cartopy.feature import NaturalEarthFeature
from cartopy import feature
from cartopy.io.shapereader import Reader
import numpy as np

from sys import argv

filename = argv[1]
print(filename)
root=Dataset(filename, 'r')

#lee datos
T2 = root.variables['T2'][:]-273.15
#T2 = root.variables['RAINC'][12]+ root.variables['RAINNC'][12]
lat = root.variables['XLAT'][0,:]
lon = root.variables['XLONG'][0,:]

# punto de interés
# ICAyCC
#punto = [-99.17625020701169, 19.326180442300444 ]
#ENCiT
#punto = [-99.17596358919606, 19.323681998871205]
punto ={}
punto['name'] = 'WRF-ICAyCC'
punto['lon'] = -99.17625020701169
punto['lat'] = 19.326180442300444
def getlat_ante(punto, lonlat ):
    i = np.where( lonlat[:,0]< punto['lat'] )[0][-1]
    return {'i':i, 'coor':lonlat[i][0] }
def getlat_post(punto, lonlat ):
    i = np.where( lonlat[:,0]> punto['lat'] )[0][0]
    return {'i':i, 'coor':lonlat[i][0] }
def getlon_ante(punto, lonlat ):
    i = np.where( lonlat[0]< punto['lon'] )[0][-1]
    return {'i':i, 'coor':lonlat[0][i] }
def getlon_post(punto, lonlat ):
    i = np.where( lonlat[0]> punto['lon'] )[0][0]
    return {'i':i, 'coor':lonlat[0][i] }
xpunto = getlon_ante(punto,  lon)
xpunto2 = getlon_post(punto, lon)
ypunto = getlat_ante(punto,  lat)
ypunto2 = getlat_post(punto, lat)
print('puntos:', xpunto, xpunto2, ypunto, ypunto2 )
pts = {}
pts['a'] = {'lon':xpunto, 'lat':ypunto}
pts['b'] = {'lon':xpunto, 'lat':ypunto2}
pts['c'] = {'lon':xpunto2, 'lat':ypunto}
pts['d'] = {'lon':xpunto2, 'lat':ypunto2}

#obtiene limites
print(lon.shape)
xgrid = np.where((lon[0]<-98.9 ) & (lon[0]>-99.4) )[0]
ygrid = np.where((lat[:,0]<19.6 ) & (lat[:,0]>19.1) )[0]
latmin = lat[ygrid[0], 0]
latmax = lat[ygrid[-1], 0]
lonmin = lon[0, xgrid[0]]
lonmax = lon[0, xgrid[-1]]
print('lon', lonmin, lonmax)
print('lat', latmin, latmax)
print('t2:', T2.shape,)
for p in pts:
    iplon = pts[p]['lon']['i']
    iplat = pts[p]['lat']['i']
    plon = pts[p]['lon']['coor']
    plat = pts[p]['lat']['coor']
    pts[p]['data'] = T2[:,iplat,iplon]
    print('lonlat', p, plat, plon, sep= ',')
    print(pts[p]['data'].shape)

def bilinear2D(pts, punto):
    print(punto)
    xp, yp = punto['lon'], punto['lat']
    A = pts['a']['data']
    B = pts['b']['data']
    C = pts['c']['data']
    D = pts['d']['data']
    xa = pts['a']['lon']['coor']
    xb = pts['b']['lon']['coor']
    xc = pts['c']['lon']['coor']
    xd = pts['d']['lon']['coor']
    ya = pts['a']['lat']['coor']
    yb = pts['b']['lat']['coor']
    yc = pts['c']['lat']['coor']
    yd = pts['d']['lat']['coor']
    v1 = A + ( B-A )*( yp-ya)/(yb-ya)
    v2 = D + ( C-D )*( yp-yd)/(yc-yd)
    return v1 + ( v2 - v1)*( xp - xa)/( xd-xa )

plt.figure(figsize= ( 9, 9), layout="constrained")
for p in pts:
    data = pts[p]['data']
    color= 'lightgray'
    if p =='b':
        color = 'lime'

    lbl = p + ' (' \
            + str( pts[p]['lon']['coor'] )\
            + ',' \
            + str( pts[p]['lat']['coor'] )\
            + ' )'
    plt.plot(data,
             #'o',
             color= color,
             label = lbl,
             )
P = bilinear2D(pts, punto)
plt.plot(P, label= punto['name'], color= 'maroon' )

def get_ruoa(filename):
    data = []
    with open(filename) as fp:
        for line in fp:
            data.append(float(line.split(',')[1]))
    return data
ruoa = get_ruoa(argv[2])
plt.plot( ruoa, label = 'RUOA')

plt.legend()
plt.grid()
plt.show()
