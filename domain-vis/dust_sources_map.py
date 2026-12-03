#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 16:22:03 2026

@author: madelinezhang
"""
## loading libraries
# import numpy as np
# import pandas as pd
# import xarray as xr
import os
# import re
# import glob
# from datetime import timedelta
import cartopy.crs as ccrs
import requests
from pathlib import Path

# set folder path 
folder_base = str(Path(__file__).resolve().parent)
os.chdir(folder_base)

if not os.path.exists('data'):
    os.mkdir('data')

# physical geography regions dataset 
url1 = 'https://naciscdn.org/naturalearth/50m/physical/ne_50m_geography_regions_points.zip'
file_name = 'ne_50m_geography_regions_points.zip'
response = requests.get(url1) 

if response.status_code == 200:
    with open(folder_base+'/data/'+file_name, 'wb') as file:
        file.write(response.content)
    print('Success: ' + file_name)
else:
    print('Fail: ' + file_name)
    
# erod dataset 
url2 = 'https://www2.mmm.ucar.edu/wrf/src/wps_files/erod.tar.bz2'
file_name = 'erod.tar.bz2'
response = requests.get(url2) 

if response.status_code == 200:
    with open(folder_base+'/data/'+file_name, 'wb') as file:
        file.write(response.content)
    print('Success: ' + file_name)
else:
    print('Fail: ' + file_name)