from typing import TYPE_CHECKING

from sqlalchemy import JSON, Column, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
  from app.models.album import Album
  from app.models.track import Track
  
# Tabla de asociacion N-M sin datos extra
track_artists = Table(
  "track_artists",
  Base.metadata,
  Column(
    "track_id",
    ForeignKey("tracks.id", ondelete="CASCADE"),
    primary_key=True
  ),
  Column(
    "artist_id",
    ForeignKey("artists.id", ondelete="CASCADE"),
    primary_key=True
  )
)


class Artist(TimestampMixin, Base):
  __tablename__ = "artists"
  
  id: Mapped[str] = mapped_column(primary_key=True)
  spotify_id: Mapped[str | None] = mapped_column(String(64), unique=True)
  name: Mapped[str] = mapped_column(String(255), index=True)
  genres: Mapped[list[str]] = mapped_column(JSON, default=list)
  popularity: Mapped[int] = mapped_column(default=0)
  image_url: Mapped[str | None] = mapped_column(String(500))
  
  albums: Mapped[list["Album"]] = relationship(
    back_populates="artist", cascade="all, delete-orphan"
  )
  tracks: Mapped[list["Track"]] = relationship(
    secondary=track_artists, back_populates="artists"
  )