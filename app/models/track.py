from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.artist import track_artists
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
  from app.models.album import Album
  from app.models.artist import Artist
  from app.models.playlist import PlaylistTrack
  
class Track(TimestampMixin, Base):
  __tablename__ = "tracks"
  
  id: Mapped[int] = mapped_column(primary_key=True)
  spotify_id: Mapped[str | None] = mapped_column(String(64), unique=True)
  title: Mapped[str] = mapped_column(String(255), index=True)
  duration_ms: Mapped[int] = mapped_column(default=0)
  track_number: Mapped[int] = mapped_column(default=1)
  explicit: Mapped[bool] = mapped_column(default=False)
  popularity: Mapped[int] = mapped_column(default=0)
  preview_url: Mapped[str | None] = mapped_column(String(500))
  
  album_id: Mapped[int] = mapped_column(
    ForeignKey("albums.id", ondelete="CASCADE"), index=True
  )
  album: Mapped["Album"] = relationship(back_populates="tracks")
  artists: Mapped[list["Artist"]] = relationship(
    secondary=track_artists, back_populates="tracks"
  )
  playlist_entries: Mapped[list["PlaylistTrack"]] = relationship(back_populates="track")