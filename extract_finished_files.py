import requests
import zipfile
import io
import os
import json
from pathlib import Path

# Use following import if storing API Key in Keychain on macOS
# In Terminal run: security add-generic-password -U -a "$USER" -s "jatos-api-key" -w
# This will prompt you to enter your JATOS API Key
# import keyring
# JATOS_API_KEY = keyring.get_password("jatos-api-key", os.getenv("USER"))

# Use following import if storing API Key in .env file
from dotenv import load_dotenv
load_dotenv()
JATOS_API_KEY = os.getenv("JATOS_API_KEY")

# This extraction is set up to get results for a specific set of component Ids
# If you want to get results for a set of study Ids, change COMPONENT_IDS in .env to STUDY_IDS
# and change all COMPONENT_IDS in this file to STUDY_IDS
COMPONENT_IDS = json.loads(os.getenv("COMPONENT_IDS"))
URL = os.getenv("URL")



json = {
    # Change to "studyIds": STUDY_IDS if you want results for specific Study Ids instead of Component Ids
    "componentIds": COMPONENT_IDS
}

headers = {
    "accept": "application/zip",
    "Authorization": f"Bearer {JATOS_API_KEY}",
}

response = requests.post(url=URL, headers=headers, json=json, stream=True)
response.raise_for_status()

# Read the streamed body into memory as a ZIP
# (fine for typical result sets; switch to a temp file if it's huge)
zip_bytes = io.BytesIO(response.content)

output_dir = Path("student_csvs")
output_dir.mkdir(exist_ok=True)

with zipfile.ZipFile(zip_bytes) as z:
    counter = 0
    for member in z.namelist():
        # Uploaded files sit under a "files/" folder; CSVs only
        if "/files/" in member and member.lower().endswith(".csv"):
            # Use the study/component result IDs in the path to keep filenames unique
            # e.g. "study_result_42/comp_result_99/files/responses.csv"
            parts = member.split("/")
            comp_result = parts[1]      # comp_result_<id>
            original_name = parts[-1]
            out_name = f"{comp_result}__{original_name}"
            
            with z.open(member) as src, open(output_dir / out_name, "wb") as dst:
                dst.write(src.read())
            print(f"Extracted: {out_name}")
            counter += 1
    print(f"Total files extracted = {counter}")