import urllib  # Import module for working with URLs
import json  # Import module for working with JSON data
import pandas as pd  # Import pandas for data manipulation
import folium  # Import folium for creating interactive maps
import datetime as dt  # Import datetime for working with dates and times
from geopy.distance import geodesic  # Import geodesic for calculating distances
from geopy.geocoders import Nominatim  # Import Nominatim for geocoding
import streamlit as st  # Import Streamlit for creating web apps

@st.cache_data

def query_station_status(url):
    with urllib.request.urlopen(url) as url:
        data = json.loads(url.read().decode())

    df = pd.DataFrame(data['data']['stations'])
    df = df[df.is_renting == 1]
    df = df[df.is_returning == 1]
    df = df.drop_duplicates(['station_id', 'last_reported'])
    df['last_reported'] = pd.to_datetime(df['last_reported'], unit='s', utc=True)
    df['time'] = data['last_updated']
    df['time'] = pd.to_datetime(df['time'], unit='s', utc=True)
    df = df.set_index('time')
    df.index = df.index.tz_localize('UTC')
    df = pd.concat([df, df['num_bikes_available_types'].apply(pd.Series)], axis=1)
    return df

def get_station_latlon(url):
    with urllib.request.urlopen(url) as url:
        data = json.loads(url.read().decode())

    latlon = pd.DataFrame(data['data']['stations'])
    return latlon

def join_latlon(df1, df2):
    df = df1.merge(df2[['station_id', 'lat', 'lon']], on='station_id', how='left')
    return df

def get_marker_color(num_bikes_available):
    if num_bikes_available > 3:
        return 'green'
    elif 0 < num_bikes_available <= 3:
        return 'yellow'
    else:
        return 'red'

def geocode(address):
    geolocator = Nominatim(user_agent='bike_share_app')
    location = geolocator.geocode(address)
    if location is None:
        return ''
    else:
        return (location.latitude, location.longitude)
