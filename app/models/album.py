import enum
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
  from app.models.artist import Artist
  from app.models.track import Track
  
  
class AlbumType(str, enum.Enum):
  album = "album"
  single = "single"
  compilation = "compilation"
  
class Album(TimestampMixin, Base):
  __tablename__ = "albums"
  
  id: Mapped[int] = mapped_column(primary_key=True)
  spotify_id: Mapped[str | None] = mapped_column(String(64), unique=True)
  title: Mapped[str] = mapped_column(String(255), index=True)
  album_type: Mapped[AlbumType] = mapped_column(Enum(AlbumType, name="album_type"), default=AlbumType.album)
  release_date: Mapped[date | None] = mapped_column(Date)
  total_tracks: Mapped[int] = mapped_column(default=0)
  cover_url: Mapped[str | None] = mapped_column(String(500))
  
  artist_id: Mapped[int] = mapped_column(
    ForeignKey("artists.id", ondelete="CASCADE"), index=True
  )
  artist: Mapped["Artist"] = relationship(back_populates="albums")
  tracks: Mapped[list["Track"]] = relationship(
    back_populates="album", cascade="all, delete-orphan"
  )