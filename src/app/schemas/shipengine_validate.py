from typing import Optional
from pydantic import BaseModel, ConfigDict

class ShipEngineValidateAddressIn(BaseModel):
    """
    Soft schema: allows empty strings, so endpoint returns 200 and marks item invalid in response.
    """
    model_config = ConfigDict(extra="ignore")

    name: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city_locality: Optional[str] = None
    state_province: Optional[str] = None
    postal_code: Optional[str] = None
    country_code: Optional[str] = None
