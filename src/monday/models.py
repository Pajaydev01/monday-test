from __future__ import annotations
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import json
from pathlib import Path


# -----------------------------
# Fixed Models (boards/columns/groups)
# -----------------------------

class BoardGroup(BaseModel):
    id: str
    title: str


class BoardColumn(BaseModel):
    id: str
    title: str
    type: str


class BoardMeta(BaseModel):
    id: str                # <-- monday IDs are opaque strings, not ints
    name: str
    workspace_id: Optional[str] = None
    owners: List[dict] = []        # monday returns [{id: "123"}]
    subscribers: List[dict] = []   # same here
    groups: List[BoardGroup] = []
    columns: List[BoardColumn] = []


# -----------------------------
# Dynamic Models (items)
# -----------------------------

class ItemColumnValue(BaseModel):
    id: str
    text: Optional[str] = None
    value: Any = None


class Item(BaseModel):
    id: str
    name: str
    board_id: str
    group_id: Optional[str] = None
    column_values: List[ItemColumnValue] = []


# -----------------------------
# Registry & Lookup Helpers
# -----------------------------

class BoardsRegistry:
    """Central lookup for fixed board/column/group metadata."""

    boards: dict[str, BoardMeta] = {}

    @classmethod
    def register(cls, key: str, meta: BoardMeta) -> None:
        cls.boards[key] = meta

    @classmethod
    def get_board(cls, key: str) -> BoardMeta:
        if key not in cls.boards:
            raise KeyError(f"Board '{key}' not registered")
        return cls.boards[key]

    @classmethod
    def get_board_id(cls, key: str) -> str:
        return str(cls.get_board(key).id)

    @classmethod
    def get_group_id(cls, board_key: str, group_title: str) -> str | None:
        board = cls.get_board(board_key)
        for group in board.groups:
            if group.title.lower() == group_title.lower():
                return group.id
        return None

    @classmethod
    def get_column_id(cls, board_key: str, column_title: str) -> str | None:
        board = cls.get_board(board_key)
        for col in board.columns:
            if col.title.lower() == column_title.lower():
                return col.id
        return None

    # -------------------------
    # Load boards from snapshot
    # -------------------------
    @classmethod
    def load_from_snapshot(cls, path: str | Path = "runtime/boards_snapshot.json") -> None:
        fpath = Path(path)
        if not fpath.exists():
            raise FileNotFoundError(
                f"Snapshot file not found at {fpath.resolve()}. Run dump_boards.py first."
            )

        snapshot = json.loads(fpath.read_text())

        # snapshot structure is { "BoardName": {<graphql payload>} }
        for board_name, meta in snapshot.items():
            board_meta = BoardMeta(**meta)
            cls.register(board_name, board_meta)


# -----------------------------
# Optional: auto-load snapshot at import
# -----------------------------

try:
    BoardsRegistry.load_from_snapshot()
except FileNotFoundError:
    # No snapshot yet, skip — user must run dump_boards first
    pass
