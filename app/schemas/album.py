from datetime import date
from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.album import AlbumType
from app.schemas.artist import ArtistSummary


class AlbumCreate(BaseModel):
  title: str = Field(min_length=1, max_length=255)
  album_type: AlbumType = AlbumType.album
  release_date: date | None = None
  total_tracks: int = Field(default=0, ge=0)
  artist_id: int
  spotify_id: str | None = None
  cover_url: str | None = None
  
  @model_validator(mode="after")
  def single_has_few_tracks(self) -> "AlbumCreate":
    if self.album_type == AlbumType.single and self.total_tracks > 3:
      raise ValueError(
        "A single can't have more than three songs"
      )
    return self
  
  
class AlbumOut(BaseModel):
  model_config = ConfigDict(from_attributes=True)
  
  id: int
  title: str
  album_type: AlbumType
  release_date: date | None
  total_tracks: int
  cover_url: str | None
  artist: ArtistSummary