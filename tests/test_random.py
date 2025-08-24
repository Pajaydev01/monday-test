import os
import sys
import pytest
from pathlib import Path

# --- Ensure project root on sys.path (for utils and src imports) ---------------
HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "src", ROOT / "src" / "app"):
    sp = str(p)
    if p.exists() and sp not in sys.path:
        sys.path.insert(0, sp)

# After sys.path is ready, import shared logger helper
from proj_utils.logging_utils import get_logger
logger = get_logger(__file__)

from src.monday import MondayClient

# --- Skip if no API key provided ----------------------------------------------
MONDAY_API_KEY = os.getenv("MONDAY_API_KEY")
if not MONDAY_API_KEY:
    logger.info("Set MONDAY_API_KEY in env to run integration tests.")
    pytest.skip("Set MONDAY_API_KEY in env to run integration tests.", allow_module_level=True)

BASE_URL = os.getenv("MONDAY_BASE_URL", "https://api.monday.com/v2")

# --- Tests --------------------------------------------------------------------
def test_me_live():
    """
    Live test against Monday.com GraphQL API.
    Requires MONDAY_API_KEY in env. Optionally MONDAY_BASE_URL.
    """
    client = MondayClient(api_key=MONDAY_API_KEY, base_url=BASE_URL)
    me = client.me()

    # Log the full response to console + file under logs/tests/test_client_integration.log
    logger.info("me() response: %s", me)

    # Assertions to ensure validity
    assert isinstance(me, dict), "Expected me() to return a dict"
    assert "id" in me and me["id"], "Expected 'id' in me() response"
    assert "name" in me and me["name"], "Expected 'name' in me() response"


# def test_create_items():
#     """
#     Live test against Monday.com GraphQL API.
#     Requires MONDAY_API_KEY in env. Optionally MONDAY_BASE_URL.
#     """
#     client = MondayClient(api_key=MONDAY_API_KEY, base_url=BASE_URL)
    
#     data = [
#         {
#             "first_name": "John",
#             "last_name": "Doe",
#             "email": "john.doe@example.com",
#             "us_phone_number_with_plus": "+14155552671",
#             "properties": {
#                 "name": "Central Park Apartment",
#                 "price": 250000,
#                 "lat": 40.712776,
#                 "lng": -74.005974,
#                 "address": "123 Main St, New York, NY",
#                 "date": "2023-01-15"
#             }
#         },
#         {
#             "first_name": "Jane",
#             "last_name": "Smith",
#             "email": "jane.smith@example.com",
#             "us_phone_number_with_plus": "+14155552672",
#             "properties": {
#                 "name": "Hollywood Hills House",
#                 "price": 320000,
#                 "lat": 34.052235,
#                 "lng": -118.243683,
#                 "address": "456 Elm St, Los Angeles, CA",
#                 "date": "2023-02-10"
#             }
#         },
#         {
#             "first_name": "Michael",
#             "last_name": "Johnson",
#             "email": "michael.johnson@example.com",
#             "us_phone_number_with_plus": "+14155552673",
#             "properties": {
#                 "name": "Lakeside Condo",
#                 "price": 275000,
#                 "lat": 41.878113,
#                 "lng": -87.629799,
#                 "address": "789 Oak St, Chicago, IL",
#                 "date": "2023-03-05"
#             }
#         },
#         {
#             "first_name": "Emily",
#             "last_name": "Davis",
#             "email": "emily.davis@example.com",
#             "us_phone_number_with_plus": "+14155552674",
#             "properties": {
#                 "name": "Houston Heights Bungalow",
#                 "price": 310000,
#                 "lat": 29.760427,
#                 "lng": -95.369804,
#                 "address": "321 Pine St, Houston, TX",
#                 "date": "2023-04-18"
#             }
#         },
#         {
#             "first_name": "Daniel",
#             "last_name": "Brown",
#             "email": "daniel.brown@example.com",
#             "us_phone_number_with_plus": "+14155552675",
#             "properties": {
#                 "name": "Phoenix Desert Villa",
#                 "price": 295000,
#                 "lat": 33.448376,
#                 "lng": -112.074036,
#                 "address": "654 Maple St, Phoenix, AZ",
#                 "date": "2023-05-12"
#             }
#         },
#         {
#             "first_name": "Olivia",
#             "last_name": "Wilson",
#             "email": "olivia.wilson@example.com",
#             "us_phone_number_with_plus": "+14155552676",
#             "properties": {
#                 "name": "Denver Mountain Cabin",
#                 "price": 400000,
#                 "lat": 39.739236,
#                 "lng": -104.990251,
#                 "address": "987 Cedar St, Denver, CO",
#                 "date": "2023-06-20"
#             }
#         },
#         {
#             "first_name": "Matthew",
#             "last_name": "Taylor",
#             "email": "matthew.taylor@example.com",
#             "us_phone_number_with_plus": "+14155552677",
#             "properties": {
#                 "name": "San Diego Beach House",
#                 "price": 285000,
#                 "lat": 32.715736,
#                 "lng": -117.161087,
#                 "address": "159 Walnut St, San Diego, CA",
#                 "date": "2023-07-08"
#             }
#         },
#         {
#             "first_name": "Sophia",
#             "last_name": "Anderson",
#             "email": "sophia.anderson@example.com",
#             "us_phone_number_with_plus": "+14155552678",
#             "properties": {
#                 "name": "San Antonio Ranch",
#                 "price": 360000,
#                 "lat": 29.424122,
#                 "lng": -98.493629,
#                 "address": "753 Birch St, San Antonio, TX",
#                 "date": "2023-08-14"
#             }
#         },
#         {
#             "first_name": "James",
#             "last_name": "Thomas",
#             "email": "james.thomas@example.com",
#             "us_phone_number_with_plus": "+14155552679",
#             "properties": {
#                 "name": "San Francisco Loft",
#                 "price": 330000,
#                 "lat": 37.774929,
#                 "lng": -122.419418,
#                 "address": "852 Spruce St, San Francisco, CA",
#                 "date": "2023-09-22"
#             }
#         },
#         {
#             "first_name": "Ava",
#             "last_name": "Martinez",
#             "email": "ava.martinez@example.com",
#             "us_phone_number_with_plus": "+14155552680",
#             "properties": {
#                 "name": "Seattle Downtown Condo",
#                 "price": 305000,
#                 "lat": 47.606209,
#                 "lng": -122.332069,
#                 "address": "951 Willow St, Seattle, WA",
#                 "date": "2023-10-30"
#             }
#         }
#     ]


#     for d in data:
#         item_name = f"{d.get("first_name")} {d.get("last_name")}"
#         column_values = {
#             "text_mkv0g960":d.get("first_name"),
#             "text_mkv0n9jh":d.get("last_name"),
#             "email_mkv0kf5x":{"email":d.get("email"),"text":d.get("email")},
#             "phone_mkv06jqw":{"phone":d.get("us_phone_number_with_plus"),"countryShortName":"US"}

#         }

#         item = client.create_item(
#             board_id="9863812859",
#             item_name=item_name,
#             column_values=column_values
#         )
#         item_id = item.get("create_item",{}).get("id","")

#         properties = d.get("properties",{})

#         if item_id and properties:

#             column_values = {
#                 "board_relation_mkv0kse7":{"item_ids":[f"{item_id}"]},
#                 "numeric_mkv08e7t":str(properties.get("price")),
#                 "location_mkv0jgrz":{"lat":properties.get("lat"),"lng":properties.get("lng"),"address":properties.get("address")},
#                 "date_mkv0d1na":{"date":properties.get("date"),"time":""}

#             }

#             item_name = properties.get("name","NO NAME")

#             item = client.create_item(
#                 board_id="9863812862",
#                 item_name=item_name,
#                 column_values=column_values
#             )


#     # Log the full response to console + file under logs/tests/test_client_integration.log
#     logger.info("create_item() response: %s", item)

#     # Assertions to ensure validity
#     assert isinstance(item, dict), "Expected create_item() to return a dict"




def test_get_items():
    """
    Live test against Monday.com GraphQL API.
    Requires MONDAY_API_KEY in env. Optionally MONDAY_BASE_URL.
    """
    client = MondayClient(api_key=MONDAY_API_KEY, base_url=BASE_URL)

    item_data = client.get_items(
        ids=["9864868460"],
        item_fields="""
            id
                column_values(ids:["color_mkv02dcb",
                "board_relation_mkv0kse7",
                "board_relation_mkv0z0bh"]){
                id
                type
                ...on BoardRelationValue{
                    linked_items{
                    id
                    board{
                        id
                    }
                    column_values(ids:["email_mkv0kf5x","color_mkv0rr3m"]){
                        id
                        
                        type
                        ...on EmailValue{
                        email
                        }
                        ...on StatusValue{
                        label
                        }
                    }
                    }
                }
                ...on StatusValue{
                    label
                }
                }
        
        """
    )


    # Log the full response to console + file under logs/tests/test_client_integration.log
    logger.info("get_items() response: %s", item_data)

    # Assertions to ensure validity
    assert isinstance(item_data, dict), "Expected me() to return a dict"