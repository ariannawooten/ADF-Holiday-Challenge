
import pandas as pd
import json
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
from shapely.geometry import shape
import streamlit as st
import streamlit.components.v1 as components
import base64
import io
import html
import matplotlib.image as mpimg


st.set_page_config(layout="wide")

###
@st.cache_data 

def load_data():
    # load health (cha) data
    img = mpimg.imread('wreath.png')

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

    faves["Song (2026)"] = faves["Song (2026)"].apply(
    lambda song: "\n".join(
        [" ".join(song.split()[i:i+2])
            for i in range(0, len(song.split()), 2)]
    ) if len(song.split()) > 2 else song
    )

    faves_dict = dict(zip(faves["name"], faves["Song (2026)"]))

    with open("us-states.geojson", "r") as f:
        geojson_data = json.load(f)

    return faves, faves_dict, geojson_data, img


faves, faves_dict, geojson_data, img = load_data()

st.title("Favorite Holiday Song by State (U.S. 2026)")

st.image(img)

st.text("Happy holidays, ADF crew! \n\n" \
        "Click on the interactive map below to hear each state's favorite holiday song of 2026. This map uses data from Google Trends, compiled by FinanceBuzz (https://financebuzz.com/popular-christmas-songs-each-state). My understanding is that FinanceBuzz recorded the most googled and/or youtubed holiday song in each state for 2026. It's not a perfect metric of the states' most popular holiday songs, but it makes a decent guess and a fun mini-project for the holidays. :) \n\n Best,\nArianna")

# Create the Matplotlib map
fig, ax = plt.subplots(figsize=(30, 30), dpi=100)

patches = []
state_paths = {}

for feature in geojson_data["features"]:

    state_name = feature["properties"]["name"]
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

    # Calculate representative point
    state_shape = shape(geometry)
    center = state_shape.representative_point()

    ax.text(
        center.x,
        center.y,
        song,
        fontsize=6,
        ha="center",
        va="center",
        wrap=True
    )

collection = PatchCollection(
    patches,
    facecolor="lightblue",
    edgecolor="white",
    linewidth=0.8
)

ax.add_collection(collection)

ax.autoscale_view()
ax.set_aspect("equal")
ax.set_xlim(-180, -65)
ax.set_ylim(17, 72)
ax.axis("off")

plt.title("Favorite Holiday Song by State", fontsize=30)

# Draw the figure so we can calculate exact pixel positions
fig.canvas.draw()

# Save map as an image in memory
image_buffer = io.BytesIO()
fig.savefig(image_buffer, format="png", dpi=100)
image_buffer.seek(0)

map_base64 = base64.b64encode(
    image_buffer.read()
).decode("utf-8")

# Get image dimensions
image_width, image_height = fig.canvas.get_width_height()

# Get the position of the map's plotting area
bbox = ax.get_window_extent()

# Prepare clickable state polygons
for feature in geojson_data["features"]:

    state_name = feature["properties"]["name"]
    geometry = feature["geometry"]

    if geometry["type"] == "Polygon":
        polygons = [geometry["coordinates"]]
    elif geometry["type"] == "MultiPolygon":
        polygons = geometry["coordinates"]
    else:
        continue

    paths = []

    for polygon in polygons:
        for ring in polygon:
            # Convert longitude/latitude to image pixels
            points = ax.transData.transform(ring)

            # Flip y-axis because image coordinates start at top
            points[:, 1] = image_height - points[:, 1]

            # Create SVG path
            path = "M " + " L ".join(
                f"{x:.1f} {y:.1f}" for x, y in points
            ) + " Z"

            paths.append(path)

    state_paths[state_name] = " ".join(paths)

# Read audio files and encode them for the browser
audio_data = {}

for _, row in faves.iterrows():

    state = row["name"]
    audio_path = row["m4a"]

    try:
        with open(audio_path, "rb") as audio_file:
            audio_data[state] = base64.b64encode(
                audio_file.read()
            ).decode("utf-8")

    except (FileNotFoundError, TypeError):
        pass

# Build clickable SVG overlay
svg_paths = []

for state, path in state_paths.items():

    svg_paths.append(
        f'<path d="{path}" '
        f'data-state="{html.escape(state, quote=True)}" '
        'fill="transparent" '
        'stroke="transparent" '
        'stroke-width="1" '
        'pointer-events="fill" '
        'class="state"/>'
    )

svg_content = "\n".join(svg_paths)

# Convert audio dictionary to JSON
audio_json = json.dumps(audio_data).replace("</", "<\\/")

# Create interactive HTML
html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
    body {{
        margin: 0;
        background: white;
        font-family: Arial, sans-serif;
    }}

    .map-container {{
        position: relative;
        width: 100%;
        max-width: 100%;
    }}

    .map-container img {{
        width: 100%;
        display: block;
    }}

    svg {{
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
    }}

    .state {{
        cursor: pointer;
    }}

    .state:hover {{
        fill: rgba(255, 180, 0, 0.35);
        stroke: black;
        stroke-width: 2;
    }}

    #status {{
        padding: 10px;
        font-size: 16px;
    }}
</style>
</head>

<body>

<div class="map-container">

    <img src="data:image/png;base64,{map_base64}">

    <svg
        viewBox="0 0 {image_width} {image_height}"
        preserveAspectRatio="none">
        {svg_content}
    </svg>

</div>

<div id="status">
    Click a state to play its favorite song!
</div>

<audio id="player"></audio>

<script>

const audioData = {audio_json};

const player = document.getElementById("player");
const status = document.getElementById("status");

document.querySelectorAll(".state").forEach(state => {{

    state.addEventListener("click", function() {{

        const stateName = this.dataset.state;

        if (!audioData[stateName]) {{
            status.textContent =
                "No audio file available for " + stateName;
            return;
        }}

        status.textContent =
            "Now playing: " + stateName;

        player.pause();
        player.src =
            "data:audio/mp4;base64," + audioData[stateName];

        player.currentTime = 0;

        player.play().catch(error => {{
            status.textContent =
                "Playback could not start. Please click the state again.";
            console.error(error);
        }});

    }});

}});

</script>

</body>
</html>
"""

# Display interactive map
components.html(
    html_code,
    height=950,
    scrolling=True
)

plt.close(fig)