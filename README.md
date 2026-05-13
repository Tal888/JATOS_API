# JATOS Results Extractor

A small Python script that automates downloading experiment result files from a [JATOS](https://www.jatos.org/) server via the JATOS API. It pulls a ZIP archive of results for a chosen set of component IDs (or study IDs), unpacks it in memory, and saves the CSVs to a local folder with unique filenames.

## Why this exists

JATOS is widely used by Psychology researchers to host online experiments and collect participant data. Reviewing student or participant submissions through the JATOS web UI is repetitive — clicking through studies, exporting result archives, and renaming files by hand.

This project came out of a conversation with a Psychology lecturer who described that workflow. Automating it with the JATOS API turns a manual, click-heavy task into a one-command download, and writes the files out with names that make it obvious which result they came from.

## Features

- Authenticates with the JATOS API using a personal Bearer token.
- Requests results for a configurable list of component IDs (or study IDs).
- Streams the response, unzips it in memory, and extracts only `.csv` files from each result's `files/` folder.
- Renames each extracted file with its `comp_result_<id>` prefix so files from different participants don't collide.
- Configuration lives in a `.env` file (with an optional macOS Keychain path for the API key).

## Prerequisites

- Python 3.9+
- A JATOS account with access to the studies/components you want to download from
- A JATOS API token (generate one from your JATOS user profile page — see the [JATOS API docs](https://www.jatos.org/JATOS-API.html))

## Installation

```bash
git clone https://github.com/Tal888/JATOS_API.git
cd JATOS_API
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install requests python-dotenv
# Optional, only if you want to use the macOS Keychain path:
pip install keyring
```

## Configuration

Create a `.env` file in the project root (an example template is below). `.env` is listed in `.gitignore` so it won't be committed.

```env
JATOS_API_KEY="your_jatos_api_token_here"
URL="https://your-jatos-server.example.com/jatos/api/v1/results"
# For a single component ID:   COMPONENT_IDS=[1]
# For multiple component IDs:  COMPONENT_IDS=[1, 2, 3]
COMPONENT_IDS="[196, 193]"
```

- `JATOS_API_KEY` — the personal Bearer token generated from your JATOS profile.
- `URL` — the `/jatos/api/v1/results` endpoint of the JATOS server you're using.
- `COMPONENT_IDS` — a JSON array of component IDs to fetch results for.

### Using study IDs instead of component IDs

If you'd rather pull results for whole studies rather than individual components:

1. In `.env`, rename `COMPONENT_IDS` to `STUDY_IDS`.
2. In `extract_finished_files.py`, replace every `COMPONENT_IDS` with `STUDY_IDS`, and change the JSON payload key from `"componentIds"` to `"studyIds"`.

### Storing the API key in macOS Keychain (optional)

If you'd prefer to keep the API key out of `.env` entirely on macOS:

1. Add the key to your Keychain:
   ```bash
   security add-generic-password -U -a "$USER" -s "jatos-api-key" -w
   ```
   You'll be prompted to paste the API token.
2. In `extract_finished_files.py`, uncomment lines 11–12 and comment out line 17:
   ```python
   import keyring
   JATOS_API_KEY = keyring.get_password("jatos-api-key", os.getenv("USER"))
   ```
3. The first run may ask for your laptop password — click **Always Allow** to skip the prompt on future runs.

## Usage

With the `.env` filled in and your virtual environment active:

```bash
python extract_finished_files.py
```

Output:
- A `student_csvs/` folder is created in the project directory (if it doesn't already exist).
- Each CSV is saved as `comp_result_<id>__<original_filename>.csv`.
- The script prints each extracted filename and a total count when done.

## How it works

1. **Load config** from `.env` (API key, server URL, component IDs).
2. **POST** to the JATOS results endpoint with `Authorization: Bearer <token>` and a JSON body of `{"componentIds": [...]}`. JATOS responds with a ZIP archive.
3. **Read the response** into a `BytesIO` buffer and open it with `zipfile.ZipFile`.
4. **Filter** archive members to those under a `files/` folder ending in `.csv`.
5. **Write** each filtered file to `student_csvs/` with a unique name derived from its `comp_result_<id>` path segment.

## Limitations and future improvements

- **`stream=True` is currently redundant** — the code calls `response.content` immediately, which buffers the full response into memory. This is fine for small result sets (a few KB to a few MB), but for very large archives it would be better to write the response to a temp file in chunks, or stream-extract directly to disk.
- **CSV only** — the extraction step hardcodes `.csv`. A future version could read a list of accepted file extensions from `.env` (e.g. `FILE_EXTENSIONS="[csv,json,txt]"`).
- **No CLI args** — everything is driven by `.env`. A small `argparse` layer could let users override component IDs, output folder, or file types per-run without editing files.
- **No retries / error handling around the network call** beyond `raise_for_status()`. Adding retry-with-backoff would make it more robust on flaky connections.

## Project structure

```
JATOS_API/
├── extract_finished_files.py   # Main script
├── .env                        # Local config (gitignored)
├── .gitignore
└── README.md
```

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
