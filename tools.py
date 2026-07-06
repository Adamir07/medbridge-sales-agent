import json
import logging
from typing import Optional
from pydantic import BaseModel, Field
from langchain_core.tools import tool

from database import InventoryDatabase

logger = logging.getLogger(__name__)
db = InventoryDatabase()

class SearchInventoryInput(BaseModel):
    """Input schema for the search_inventory tool."""
    make: Optional[str] = Field(None, description="The manufacturer or make of the vehicle (e.g., 'Honda', 'Toyota').")
    model: Optional[str] = Field(None, description="The specific model of the vehicle (e.g., 'Civic', 'F-150').")
    max_price: Optional[float] = Field(None, description="The maximum price the user is willing to pay.")
    year: Optional[int] = Field(None, description="The specific manufacturing year of the vehicle.")
    color: Optional[str] = Field(None, description="The desired color of the vehicle.")

@tool("search_inventory", args_schema=SearchInventoryInput)
def search_inventory(make: Optional[str] = None, 
                     model: Optional[str] = None, 
                     max_price: Optional[float] = None, 
                     year: Optional[int] = None, 
                     color: Optional[str] = None) -> str:
    """
    Query the MedBridge vehicle inventory database to find available cars.
    Provide as many parameters as possible based on the user's request.
    Returns a JSON string containing a list of matched vehicles or a message indicating no matches.
    """
    try:
        results = db.search(make=make, model=model, max_price=max_price, year=year, color=color)
        
        if not results:
            return json.dumps({
                "status": "success",
                "message": "No vehicles matched the specified criteria.",
                "data": []
            })
            
        return json.dumps({
            "status": "success",
            "count": len(results),
            "data": results
        })
    except Exception as e:
        logger.error(f"Error executing search_inventory tool: {e}")
        return json.dumps({
            "status": "error",
            "message": f"An error occurred while querying the database: {str(e)}"
        })
