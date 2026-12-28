#!/usr/bin/env python

# @title: Configuration files
# @brief: A configuration file is to simply write a separate file
# that contains Python code. 

#----------- Configuration area -------------------------

# setting for detector code
import os

folder = "/var/www/html/golden-time/sensor/"
GPIO_PIN_NO = 11
search_path="../audio/"
play_break_time_sec = 3


# setting for mysql database code
host = "localhost"
user = "root"
password = os.environ.get("DB_PASSWORD", "")  # set the DB_PASSWORD environment variable
db = "sbdb"
