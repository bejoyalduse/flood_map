import os
import io
import zipfile
import requests

# List of panel IDs (edit this list)
PANEL_IDS = [
    "0150070005B",
"0150070010B",
"0150070015B",
"0150070020B",
"0150070030B",
"0150070035B"
]

BASE_URL = "https://msc.fema.gov/portal/downloadProduct?productID="

# Output folder for JPGs
OUT_DIR = "flood_maps"
os.makedirs(OUT_DIR, exist_ok=True)

def download_and_extract_jpg(panel_id):
    url = BASE_URL + panel_id
    print(f"Downloading {panel_id} from {url} ...")

    resp = requests.get(url, stream=True)
    resp.raise_for_status()  # raise error if HTTP issue

    # Treat content as a ZIP file in memory
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        # Find all JPG/JPEG files
        jpg_names = [n for n in zf.namelist()
                     if n.lower().endswith((".jpg", ".jpeg"))]

        if not jpg_names:
            print(f"No JPG found in ZIP for panel {panel_id}")
            return

        # If more than one JPG, you can loop; here we just take the first
        for idx, name in enumerate(jpg_names, start=1):
            # Create output filename: PANELID.jpg or PANELID_2.jpg, etc.
            ext = os.path.splitext(name)[1].lower()
            if len(jpg_names) == 1:
                out_name = f"{panel_id}{ext}"
            else:
                out_name = f"{panel_id}_{idx}{ext}"

            out_path = os.path.join(OUT_DIR, out_name)
            print(f"  Extracting {name} -> {out_path}")
            with zf.open(name) as src, open(out_path, "wb") as dst:
                dst.write(src.read())

for pid in PANEL_IDS:
    try:
        download_and_extract_jpg(pid)
    except Exception as e:
        print(f"Error processing {pid}: {e}")
