@echo off
cd /d C:\Bourse\Station_CH_Wavecandle
python dev_studio\station_dev_studio.py %*
if errorlevel 1 pause
