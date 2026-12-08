from re import M

import pandas as pd
import json
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
from shapely.geometry import shape
import streamlit as st
import streamlit.components.v1 as components
import base64

###
@st.cache_data 

def load_data():
    # load health (cha) data
    faves = pd.read_csv('fave_song_by_state.csv')

    faves = faves.rename(columns={'State': 'name'})
    audio_dict = {'The Christmas Song (Merry Christmas To You)': 'audio/The Christmas song (merry Christmas).m4a', 
              'Deck The Halls': 'audio/Deck the halls.m4a', 
              'Jingle Bells': 'audio/Jingle bells.m4a', 
              'Last Christmas': 'audio/Last Christmas.m4a',
              'Santa Baby': 'audio/Santa Baby.m4a',
              'Underneath The Tree': 'audio/Underneath the tree.m4a',
              'Let It Snow! Let It Snow! Let It Snow!': 'audio/Let it snow.m4a',
              'Feliz Navidad': 'audio/Feliz Navidad.m4a',
              'White Christmas': 'audio/White Christmas.m4a',
              'Run Rudolph Run': 'audio/Run Rudolph run.m4a',
              "It's The Most Wonderful Time Of The Year": "audio/It's the most wonderful time of the year.m4a",
              'All I Want For Christmas Is You':'audio/All I want for Christmas is you.m4a',
              'Wonderful Christmastime': 'audio/Wonderful Christmas time.m4a',
              'Jingle Bell Rock': 'audio/Jingle bell rock.m4a',
              "Rockin' Around The Christmas Tree": 'audio/Rockin around the Christmas tree.m4a',
              'Blue Christmas': 'audio/Blue Christmas.m4a',
              'Christmas Time Is Here': 'audio/Christmas time is here.m4a'
              }

    faves['m4a'] = faves['Song (2026)'].map(audio_dict)

    # split up song names with a line break
    faves["Song (2026)"] = faves["Song (2026)"].apply(
        lambda song: "\n".join(
            [" ".join(song.split()[i:i+2])
            for i in range(0, len(song.split()), 2)]
        ) if len(song.split()) > 2 else song
    )

    faves_dict = dict(zip(faves["name"], faves["Song (2026)"]))

    # Load GeoJSON
    with open("us-states.geojson", "r") as f:
        geojson_data = json.load(f)

    return faves, faves_dict, geojson_data

load_data()

faves, faves_dict, geojson_data = load_data()

st.set_page_config(layout="wide")
st.title("Favorite Holiday Song by State (U.S. 2026)")
st.text("It's TIIIIIiiiiime")

fig, ax = plt.subplots(figsize=(30,30), dpi=200)

patches = []

# Loop through states
for feature in geojson_data["features"]:

    state_name = feature["properties"]["name"]

    # Get favorite song for this state
    song = faves_dict.get(state_name, "Unknown")

    geometry = feature["geometry"]
    geom_type = geometry["type"]
    coordinates = geometry["coordinates"]

    if geom_type == "Polygon":
        polygons = [coordinates]
    elif geom_type == "MultiPolygon":
        polygons = coordinates
    else:
        continue

    for polygon in polygons:
        exterior = polygon[0]

        patches.append(
            Polygon(exterior, closed=True)
        )

    # Calculate approximate label location
    # Using the largest polygon for MultiPolygon states
    largest_polygon = max(
        polygons,
        key=lambda p: len(p[0])
    )

    # Calculate a representative point inside the state
    state_shape = shape(geometry)
    center = state_shape.representative_point()

    center_lon = center.x
    center_lat = center.y

    # Add song title to map
    ax.text(
        center_lon,
        center_lat,
        song,
        fontsize=10,
        ha="center",
        va="center",
        wrap=True
    )

# Draw state polygons
collection = PatchCollection(
patches,
facecolor="lightblue",
edgecolor="white",
linewidth=0.8
)

ax.add_collection(collection)


ax.autoscale_view() # the file crashes if you take this out
ax.set_aspect("equal")
ax.set_xlim(-180, -65) # ax.set_xlim(-180, -65) to include alaska and hawaii, use -125 to cut them off
ax.set_ylim(17, 72)

ax.axis("off")

plt.title("Favorite Holiday Song by State", fontsize=60)

st.pyplot(fig)  # Makes the plot appear in streamlit
plt.show()

# adding the clickable audio

fig.savefig( #make map into a a png
    "map.png",
    dpi=200,
    bbox_inches="tight"
)



st.audio("audio/Blue Christmas.m4a", format="audio/wav", start_time=0, sample_rate=None, end_time=None, loop=False, autoplay=False, alt=None, width="stretch")
