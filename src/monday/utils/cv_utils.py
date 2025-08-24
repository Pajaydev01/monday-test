#!/usr/bin/env python3

from typing import Any, Dict

def prepare_col_vals(obj: Any) -> Any:
    """
    Recursively walk a Python object parsed from JSON.
    Whenever a dict key named 'column_values' contains a list of dicts with 'id',
    replace it with a dict keyed by each element's 'id'. Values are transformed recursively.
    """
    if isinstance(obj, dict):
        out: Dict[str, Any] = {}
        for k, v in obj.items():
            if k == "column_values" and isinstance(v, list) and all(isinstance(e, dict) and "id" in e for e in v):
                out[k] = { e["id"]: prepare_col_vals(e) for e in v }
            else:
                out[k] = prepare_col_vals(v)
        return out
    elif isinstance(obj, list):
        return [prepare_col_vals(x) for x in obj]
    else:
        return obj