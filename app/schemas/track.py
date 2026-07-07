from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.artist import ArtistSummary


class TrackBase(BaseModel):
  title: str = Field(min_length=1, max_length=255)
  duration_ms: int = Field(ge=0)
  track_number: int = Field(default=1, ge=1)
  explicit: bool = False
  preview_url: str | None = None
  
  @field_validator("title")
  @classmethod
  def strip_title(cls, v: str) -> str:
    v = v.strip()
    if not v:
      raise ValueError("Title can not be empty")
    return v
  
  
class TrackCreate(TrackBase):
  spotify_id: str | None = None
  album_id: int
  artist_ids: list[str] = Field(min_length=1)
  
  
class TrackOut(TrackBase):
  model_config = ConfigDict(from_attributes=True)
  
  id: int
  spotify_id: str | None
  popularity: int
  album_id: int
  artists: list[ArtistSummary] = []
  
  @property
  def duration_formatted(self) -> str:
    total = self.duration_ms // 1000
    return f"{total // 60}:{total % 60:02d}"