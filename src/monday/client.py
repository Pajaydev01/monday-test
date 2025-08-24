from __future__ import annotations
import os, json, httpx, time, re
from typing import Any, Dict, Optional, List
from .utils.cv_utils import prepare_col_vals

MONDAY_API_URL = os.getenv("MONDAY_API_URL", "https://api.monday.com/v2")
MONDAY_API_KEY = os.getenv("MONDAY_API_KEY", "")


class MondayClient:
    """
    A client for interacting with the Monday.com GraphQL API.

    This client provides methods to perform common Monday operations such as
    retrieving the current user, creating items, updating column values,
    moving items between groups, creating updates on items, and querying items.

    Attributes
    ----------
    base_url : str
        The base URL for the Monday.com API. Defaults to the MONDAY_API_URL environment variable.
    api_key : str
        The API key used to authenticate requests. Defaults to MONDAY_API_KEY environment variable.
    _client : httpx.Client
        The underlying HTTP client used to send requests.
    """

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        Initialize the MondayClient.

        Parameters
        ----------
        api_key : str, optional
            Monday.com API key. If not provided, the `MONDAY_API_KEY` environment variable will be used.
        base_url : str, optional
            Monday.com API base URL. If not provided, defaults to `MONDAY_API_URL` environment variable.
        """
        self.base_url = base_url or MONDAY_API_URL
        self.api_key = api_key or MONDAY_API_KEY
        self._client = httpx.Client(timeout=30.0, headers={
            "Authorization": self.api_key,
            "Content-Type": "application/json"
        })

    def _post(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Internal method to send GraphQL queries/mutations to Monday.com.

        Implements basic rate-limiting backoff on HTTP 429 responses.

        Parameters
        ----------
        query : str
            The GraphQL query or mutation string.
        variables : dict, optional
            Variables to pass into the GraphQL query.

        Returns
        -------
        dict
            Parsed response data from Monday.com API.

        Raises
        ------
        RuntimeError
            If the API response contains errors.
        httpx.HTTPStatusError
            If the HTTP request fails.
        """
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        while True:
            resp = self._client.post(self.base_url, json=payload)
            if resp.status_code == 429:
                time.sleep(0.5)  # simple backoff for rate limiting
                continue
            resp.raise_for_status()
            data = resp.json()
            if "errors" in data:
                raise RuntimeError(f"Monday API error: {data['errors']}")
            return prepare_col_vals(data["data"])

    def me(self) -> Dict[str, Any]:
        """
        Get the details of the currently authenticated user.

        Returns
        -------
        dict
            A dictionary containing the user's `id` and `name`.

        Example
        -------
        >>> client.me()
        {'id': '12345678', 'name': 'John Doe'}
        """
        q = "query { me { id name } }"
        return self._post(q)["me"]

    def create_item(self, board_id: int, item_name: str, group_id: Optional[str] = None,
                    column_values: Optional[Dict[str, Any]] = None,
                    item_fields: str = "id, name, url") -> Dict[str, Any]:
        """
        Create a new item on a board.

        Parameters
        ----------
        board_id : int
            The ID of the board where the item should be created.
        item_name : str
            The name of the item to create.
        group_id : str, optional
            The group ID where the item should be created. If omitted, defaults to the first group.
        column_values : dict, optional
            Key-value pairs for initializing column values. Must be JSON serializable.
        item_fields : str, default="id, name, url"
            The fields to return for the created item.

        Returns
        -------
        dict
            The created item's data (fields as defined in `item_fields`).

        See Also
        --------
        https://developer.monday.com/api-reference/reference/items#create_item
        """
        q = f"""
        mutation($boardId: ID!, $itemName: String!, $groupId: String, $colVals: JSON) {{
          create_item(board_id: $boardId, item_name: $itemName, group_id: $groupId, column_values: $colVals) {{ {item_fields} }}
        }}
        """

        vars = {"boardId": board_id, "itemName": item_name, "groupId": group_id,
                "colVals": json.dumps(column_values or {})}
        return self._post(q, vars)

    def change_multiple_column_values(self, board_id: int, item_id: int,
                                      column_values: Dict[str, Any],
                                      column_fields: str = "id") -> Dict[str, Any]:
        """
        Change multiple column values for an item.

        Parameters
        ----------
        board_id : int
            The ID of the board.
        item_id : int
            The ID of the item to update.
        column_values : dict
            Dictionary of column values to update. Must be JSON serializable.
        column_fields : str, default="id"
            Fields to return after updating.

        Returns
        -------
        dict
            The updated item with the specified fields.

        See Also
        --------
        https://developer.monday.com/api-reference/reference/column-values-v2#change-multiple-column-values
        """
        q = f"""
        mutation($boardId: ID!, $itemId: ID!, $colVals: JSON!) {{
          change_multiple_column_values(board_id: $boardId, item_id: $itemId, column_values: $colVals) {{ {column_fields} }}
        }}
        """
        vars = {"boardId": board_id, "itemId": item_id, "colVals": json.dumps(column_values)}
        return self._post(q, vars)

    def move_item_to_group(self, board_id: int, item_id: int, group_id: str) -> Dict[str, Any]:
        """
        Move an item to a different group on the same board.

        Parameters
        ----------
        board_id : int
            The ID of the board containing the item.
        item_id : int
            The ID of the item to move.
        group_id : str
            The target group ID.

        Returns
        -------
        dict
            A dictionary containing the moved item's ID.

        See Also
        --------
        https://developer.monday.com/api-reference/reference/items#move_item_to_group
        """
        q = f"""
        mutation($itemId: ID!, $groupId: String!) {{
          move_item_to_group(item_id: $itemId, group_id: $groupId) {{ id }}
        }}
        """
        vars = {"itemId": item_id, "groupId": group_id}
        return self._post(q, vars)

    def create_update(self, item_id: int, body: str, update_fields: str = "id") -> Dict[str, Any]:
        """
        Create an update (comment) on an item.

        Parameters
        ----------
        item_id : int
            The ID of the item to comment on.
        body : str
            The content of the update message.
        update_fields : str, default="id"
            Fields to return for the created update.

        Returns
        -------
        dict
            The created update's data (fields as defined in `update_fields`).

        See Also
        --------
        https://developer.monday.com/api-reference/reference/updates#create_update
        """
        q = f"""
        mutation($itemId: ID!, $body: String!) {{
          create_update (item_id: $itemId, body: $body) {{ {update_fields} }}
        }}
        """
        return self._post(q, {"itemId": item_id, "body": body})

    def get_items(
        self,
        ids: Optional[List[int]] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
        exclude_nonactive: Optional[bool] = None,
        newest_first: Optional[bool] = None,
        item_fields: str = "id, name, url",
        field_args: Optional[Dict[str, Dict[str, Any]]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query one or many items (root-level only).

        Parameters
        ----------
        ids : list[int], optional
            Specific item/subitem/parent item IDs to return (max 100).
        limit : int, optional
            Number of items to return (default 25 if omitted by API).
        page : int, optional
            Page number to return (1-indexed).
        exclude_nonactive : bool, optional
            Exclude inactive/deleted items (works only with `ids`).
        newest_first : bool, optional
            Sort items by most recently created first.
        item_fields : str, default="id, name, url"
            GraphQL selection set for each item. Example:
            "id, name, board { id name }, column_values { id text }"
        field_args : dict[str, dict[str, Any]], optional
            Per-field arguments for fields that accept their own args.
            Supported keys and args:
                - "assets": {"assets_source": <AssetsSource>}
                - "column_values": {"ids": [<str>, ...]}
                - "linked_items": {"linked_board_id": <ID>, "link_to_item_column_id": <str>}
                - "updates": {"limit": <int>, "page": <int>}

            Example:
            field_args={
                "updates": {"limit": 50},
                "column_values": {"ids": ["status", "due_date"]},
                "linked_items": {"linked_board_id": 12345, "link_to_item_column_id": "connect_boards"}
            }

        Returns
        -------
        list[dict]
            The list of items matching the query with the requested fields.

        Raises
        ------
        ValueError
            If more than 100 IDs are provided.
        RuntimeError
            If the API returns an error.

        Notes
        -----
        * You can only query `items` at the root level per Monday's API.
        * When providing `ids`, Monday allows up to 100 at a time.
        """

        if ids is not None and len(ids) > 100:
            raise ValueError("You can request at most 100 item IDs at once.")

        # Build root-level variable definitions and arguments
        var_defs: List[str] = []
        items_args: List[str] = []
        variables: Dict[str, Any] = {}

        def add_root_arg(name: str, value: Any, gtype: str):
            if value is None:
                return
            var_defs.append(f"${name}: {gtype}")
            items_args.append(f"{name}: ${name}")
            variables[name] = value

        add_root_arg("ids", ids, "[ID!]")
        add_root_arg("limit", limit, "Int")
        add_root_arg("page", page, "Int")
        add_root_arg("exclude_nonactive", exclude_nonactive, "Boolean")
        add_root_arg("newest_first", newest_first, "Boolean")

        # Supported field-level args and their GraphQL types
        FIELD_ARG_TYPES: Dict[str, Dict[str, str]] = {
            "assets": {"assets_source": "AssetsSource"},
            "column_values": {"ids": "[String]"},
            "linked_items": {
                "linked_board_id": "ID!",
                "link_to_item_column_id": "String!",
            },
            "updates": {"limit": "Int", "page": "Int"},
        }

        # Helper to inject "(...)" after a top-level field name in the selection set
        def inject_field_args(selection: str, field: str, arg_sig: str) -> str:
            # Do nothing if args already present, e.g., "updates("
            if f"{field}(" in selection:
                return selection
            # Replace only top-level occurrences: field { ... }  OR field, / field\n
            pattern = rf"(\b{re.escape(field)}\b)(\s*(\{{|,|\n))"
            return re.sub(pattern, rf"\1{arg_sig}\2", selection)

        # Prepare field-level arguments (variables + selection rewriting)
        if field_args:
            for field_name, args_dict in field_args.items():
                if field_name not in FIELD_ARG_TYPES:
                    raise ValueError(
                        f"Unsupported field for arguments: '{field_name}'. "
                        f"Supported: {', '.join(FIELD_ARG_TYPES.keys())}"
                    )
                arg_parts: List[str] = []
                for arg_key, arg_val in args_dict.items():
                    if arg_key not in FIELD_ARG_TYPES[field_name]:
                        raise ValueError(
                            f"Unsupported argument '{arg_key}' for field '{field_name}'. "
                            f"Supported: {', '.join(FIELD_ARG_TYPES[field_name].keys())}"
                        )
                    vname = f"{field_name}_{arg_key}"
                    vtype = FIELD_ARG_TYPES[field_name][arg_key]
                    var_defs.append(f"${vname}: {vtype}")
                    variables[vname] = arg_val
                    arg_parts.append(f"{arg_key}: ${vname}")
                if arg_parts:
                    arg_sig = f"({', '.join(arg_parts)})"
                    item_fields = inject_field_args(item_fields, field_name, arg_sig)

        var_defs_str = f"({', '.join(var_defs)})" if var_defs else ""
        items_args_str = f"({', '.join(items_args)})" if items_args else ""

        q = f"""
        query{var_defs_str} {{
          items{items_args_str} {{
            {item_fields}
          }}
        }}
        """

        return self._post(q, variables)["items"]

    def items_page(self):
        """
        https://developer.monday.com/api-reference/reference/items-page
        
        """