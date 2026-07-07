from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class ArtistBase(BaseModel):
  name: str = Field(min_length=1, max_length=255)
  genres: list[str] = []
  popularity: int= Field(default=0, ge=0, le=100)
  image_url: str | None = None
  
class ArtistCreate(ArtistBase):
  spotify_id: str | None = None
  
  
class ArtistUpdate(BaseModel):
  name: str | None = Field(default=None, min_length=1, max_length=255)
  genres: list[str] | None = None
  popularity: int | None = Field(default=None, ge=0, le=100)
  image_url: str | None = None
  

class ArtistOut(ArtistBase):
  model_config = ConfigDict(from_attributes=True)
  
  id: int
  spotify_id: str | None
  created_at: datetime
  
  
class ArtistSummary(BaseModel):
  model_config = ConfigDict(from_attributes=True)
  id: int
  name: str