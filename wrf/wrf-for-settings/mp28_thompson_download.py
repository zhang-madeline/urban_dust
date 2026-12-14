#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 14 18:13:38 2026

@author: madelinezhang
"""
# load libraries
import os
import requests
from pathlib import Path

# Thompson aerosol aware download
folder_base = str(Path(__file__).resolve().parent)
os.chdir(folder_base)

if not os.path.exists('data'):
    os.mkdir('data')

url = 'http://www2.mmm.ucar.edu/wrf/src/wps_files/QNWFA_QNIFA_SIGMA_MONTHLY.dat.bz2'
file_name = 'QNWFA_QNIFA_SIGMA_MONTHLY.dat.bz2'
response = requests.get(url) 

if response.status_code == 200:
    with open(folder_base+'/data/'+file_name, 'wb') as file:
        file.write(response.content)
    print('Success: ' + file_name)
else:
    print('Fail: ' + file_name)