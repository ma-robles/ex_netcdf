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


lon = lon[ygrid[0]:ygrid[-1], xgrid[0]:xgrid[-1]]
lat = lat[ygrid[0]:ygrid[-1], xgrid[0]:xgrid[-1]]
T2 = T2[0][ygrid[0]:ygrid[-1], xgrid[0]:xgrid[-1]]


proj = ccrs.PlateCarree()
plt.figure(figsize= ( 6, 6), layout="constrained")
ax_lim= [lonmin, lonmax, latmin, latmax]
ax = plt.axes(projection= proj)
ax.set_extent(ax_lim, proj)
#dibuja grid
ax.gridlines(draw_labels=["top", "right"], dms=True, x_inline=False, y_inline=False)
#dibuja lineas de costa
ax.coastlines()


#carga estados de shp local
estados= feature.ShapelyFeature(
        Reader('../ne_10m_admin_1_states_provinces.shp').geometries(),
        ccrs.PlateCarree(),
        )
ax.add_feature(estados,
    edgecolor='black',
    facecolor= 'None',
    zorder=13,
    )
punto ={}
punto['name'] = 'ICAyCC'
punto['lon'] = -99.17625020701169
punto['lat'] = 19.326180442300444

# graficacion de variable sin interpolación
var_map = plt.pcolormesh(lon, lat, T2, transform= proj , zorder=1 )
#color bar
cbar=plt.colorbar(
        var_map,
        #ax=ax,
        #shrink=0.75,
        orientation='horizontal',
        aspect=50,
        pad=0.02,
        fraction=0.03,
        )
cbar.ax.set_xlabel('Temperatura a 2m [C]')
ax.scatter(lon, lat, c='r', marker='+')
#IcayCC
ax.scatter(punto['lon'], punto['lat'], c='b', marker='*')
#encit
#ax.scatter(-99.17596358919606, 19.323681998871205, c='c', marker='*')

plt.savefig('figure_nc.png')
