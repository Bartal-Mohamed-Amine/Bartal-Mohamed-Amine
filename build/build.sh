#!/bin/sh
# Redraw every image: pip install fonttools, then ./build.sh
cd "$(dirname "$0")" && python3 city.py && python3 districts.py
