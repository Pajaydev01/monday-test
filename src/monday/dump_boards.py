# src/monday/dump_boards.py
"""
Utility script to fetch monday.com board metadata and dump as JSON.
Run:
    poetry run python -m src.monday.dump_boards
or
    python -m src.monday.dump_boards

Requires:
    - MONDAY_API_KEY in your .env
    - MONDAY_API_URL (default https://api.monday.com/v2)
"""

import os
import json
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

MONDAY_API_KEY = os.getenv("MONDAY_API_KEY")
MONDAY_API_URL = os.getenv("MONDAY_API_URL", "https://api.monday.com/v2")

# Adjust this list to your boards of interest (IDs from monday_boards_documentation.md)
BOARD_IDS = [
    int(os.getenv("PROPERTIES_BOARD_ID", "0")),
    int(os.getenv("CONTACTS_BOARD_ID", "0")),
    int(os.getenv("LEADS_BOARD_ID", "0")),
    int(os.getenv("PIPELINE_BOARD_ID", "0")),
]

OUTFILE = Path("runtime/boards_snapshot.json")
OUTFILE.parent.mkdir(parents=True, exist_ok=True)


def fetch_board_meta(board_id: int) -> dict:
    query = """
    query {
    boards(ids: %s) {
        id
        name
        workspace_id
        subscribers { id }
        owners { id }
        groups { id title }
        columns { id title type }
    }
    }
    """% board_id

    payload = {
        "query": query,
        "variables": {"board_id": [str(board_id)]},  # must be list of strings
    }
    headers = {
        "Authorization": MONDAY_API_KEY,
        "Content-Type": "application/json",
    }

    resp = requests.post(MONDAY_API_URL, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    if "errors" in data:
        raise Exception(data["errors"])
    return data["data"]["boards"][0]


def main():
    snapshot = {}
    for bid in BOARD_IDS:
        if bid == 0:
            continue
        print(f"Fetching board {bid}...")
        board_meta = fetch_board_meta(bid)
        snapshot[board_meta["name"]] = board_meta

    OUTFILE.write_text(json.dumps(snapshot, indent=2))
    print(f"✅ Snapshot written to {OUTFILE.resolve()}")


if __name__ == "__main__":
    main()
