from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import JSONResponse
from src.monday import MondayClient
from src.monday.models import BoardsRegistry
router = APIRouter()


@router.post("/webhooks/new-inquiry")
async def new_inquiry_received(request: Request):
    body = await request.json()

    #data_model validate
    
    client = MondayClient()
    
    #Uncomment later:
    """property_id = payload.property_id
    email = payload.email"""

    ## DON'T DELETE THIS OR UNCOMMENT!
    items_fields = """id
    column_values(ids:["color_mkv02dcb",
      "board_relation_mkv0kse7",
    "board_relation_mkv0z0bh",
    "board_relation_mkv15kcp"]){
      id
      type
      ...on BoardRelationValue{
        linked_items{
          id
          column_values(ids:["email_mkv0kf5x","color_mkv0rr3m",
          									"email_mkv05bk0", "color_mkv1gzhp",
          									"board_relation_mkv05mgx",
          									"color_mkv0k936",
          									"board_relation_mkv06g9r"]){
            id
            type
            ...on EmailValue{
              email
            }
            ...on StatusValue{
              label
            }
            ...on BoardRelationValue{
              linked_item_ids
              id
            }
          }
        }
      }
      ...on StatusValue{
        label
      }
    }
        """
    


    # Get
    property_data = client.get_items(
        #Uncomment later: ids=[property_id],
        item_fields=items_fields
    )

    ## Exit if no property found
    #Uncomment later:
    """if not property_data:
        return JSONResponse({
        "result":"sample"
    })"""


    # Needs to be assigned during workflow. Might not have value at all.
    

    # Buyer Contact Data
    buyer_contact = None
    buyer_contact_type = None
    buyer_contact_item_id = None
    

    ## Buyer Deal Data
    buyer_contact_deal = None
    buyer_contact_deal_id = None
    buyet_contact_deal_status = None
    prop_deal_status = None

    # Buyer Lead Data
    buyer_lead = None
    buyer_lead_status = None

    # Seller Data
    prop_sellers = []


    allowed_selling_status = ["In Preparation","Listed (Active)"]
    disallowed_contact_types = ["Blacklist"]
    allowed_lead_status = ["Unresponsive", "Disqualified"]

    property_item = property_data[0]
    prop_cv = property_item["column_values"]

    # Check If Property Status is allowed
    #Uncomment later:
    """prop_selling_status = prop_cv["color_mkv02dcb"]["label"]
    if prop_selling_status not in allowed_selling_status:
        return JSONResponse({
        "result":"sample"
    })"""


    # Fetch Property Seller, Exit if None
    #Uncomment later:
    """prop_sellers = prop_cv["board_relation_mkv0kse7"].get("linked_items",[])
    if not prop_sellers:
        ## Send notification to your user_id and exit
        return JSONResponse({
            "result":"sample"
        })
    prop_seller = prop_sellers[0]"""    
    

    # Fetch Property Buyers
    #Uncomment later:
    prop_buyers = ["list_of_property_buyers_items"] 
    for buyer in prop_buyers:
        buyer_cv = buyer.get("column_values",{})

        # Check if email_mkv0kf5x equals to payload.email (Contacts Board email id)
        if True:
            """buyer_contact = 
            buyer_contact_item_id = 
            buyer_contact_type = """
            
            break

        # Check if email_mkv05bk0 equals to payload.email (Leads Board email id)
        elif True:
            """buyer_lead = 
            buyer_lead_item_id=
            buyer_lead_status=
            break"""
    

    # If Buyer Contact is Found
    if buyer_contact:

        # If Contact Type is disallowed, return data and do nothing
        if buyer_contact_type in disallowed_contact_types:
                return JSONResponse({
                    "result":"sample"
                })
        
        # Fetch Property Deals and Check if Buyer in Contacts (Deal Already Created for this proeprty and Buyer)
        prop_deals = prop_cv["board_relation_mkv15kcp"].get("linked_items",[])
        for prop_deal in prop_deals:
            #prop_deal_cv = 
            #prop_deal_status = 
            #prop_deal_contacts = 
            #prop_deal_contact_ids = 

            # When checking if item id is in related item ids of monday column values, always make sure to use either str or int only, it could be mixed
            #if str(buyer_contact_item_id) in prop_deal_contact_ids:
                #buyer_contact_deal = prop_deal
                #buyer_contact_deal_id = prop_deal.get("id",None)
                #buyet_contact_deal_status = prop_deal_status
                break
        
        # If Matching Deal is found, and it's status us set to Lost, change its status column value label to "Reconsideration"
        if buyer_contact_deal and buyet_contact_deal_status in ["Lost"]:
            
            # Create Dict for updating deal column values (Status label to lost)

            ## Send Notification to yourself

            ## Call Client to change_multiple_column_values
            
            return JSONResponse({
                "result":"sample"
            })
        

        # Somethign is wrong, if Buyer is associated to Property and no relevant Deal is found, 
        elif not buyer_contact_deal:
            
            # send notification to yourself

            return JSONResponse({
                "result":"sample"
            })
    
    # If no Buyer Contact is found, check if Lead exists
    elif buyer_lead:

        # If Lead is some of allowed_lead_statuses, change status column value label to Reconsideration
        if buyer_lead_status in allowed_lead_status:

            #create column values dict to update lead column values (status) with new label value

            # Call Client to Change multiple column values
            
            ## Send Notification to yourself
            
            return JSONResponse({
                "result":"sample"
            })
    

    # If no Buyer Or Lead Found for property_id, create new lead with data from payload
    else:
        """
        
        # create dict with column values to create Lead Item

        # Call Client to Create new Item

        # Send Notification to yourself
        """


    
    return JSONResponse({
        "result":"sample"
    })
@router.post("/webhooks/publish-listing")
async def publish_listing(request: Request):
    payload = await request.json()

    # Example: get IDs via helpers
    props_id = BoardsRegistry.get_board_id(payload["name"])
    email_col_id = BoardsRegistry.get_column_id(payload["name"], payload["column"])
    board = BoardsRegistry.get_board(payload["name"])

    # now use these IDs in your GraphQL mutations
    return {"ok": True, "summary": "Listing published", "board_id": props_id, "email_col_id": email_col_id, "board_name": board.name}
