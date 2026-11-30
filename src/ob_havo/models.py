from pydantic import BaseModel, Field


class Havo(BaseModel):
    """Bitta shaharning ob-havosi."""
    shahar: str
    harorat: float = Field(ge=-60, le=60)  # -60 dan 60 gacha