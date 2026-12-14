# README for Sensitivity Experiments (sens_exp)

Process for running:
- Use function wps_chem_intel
- Set up namelist.input and namelist.wps
- Run geogrid
- Run metgrid



## running mp_physics = 28

Link to WRF Users Page guide for [mp_physics=28](https://www2.mmm.ucar.edu/wrf/users/physics/mp28_updated.html)

Brief Summary:
- Download QNWFA_QNIFA_SIGMA_MONTHLY.dat via [link](http://www2.mmm.ucar.edu/wrf/src/wps_files/QNWFA_QNIFA_SIGMA_MONTHLY.dat.bz2)
	- Can use download script: wrf/wrf-for-settings/mp28_thompson_download.py
	- Unzip file via `bunzip2 QNWFA_QNIFA_SIGMA_MONTHLY.dat.bz2`
- Add file to WPS folder
- Add to namelist under &metgrid 
	- `constants_name = 'QNWFA_QNIFA_SIGMA_MONTHLY.dat'`
- Run metgrid.exe
- Add to namelist for real.exe and wrf.exe
	- `&domains
	wif_input_opt = 1
	num_wif_levels = 30

	&physics
	mp_physics = 28, 28, 28,
	use_aero_icbc = .true.` 

