from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
  from app.models.track import Track
  from app.models.user import User
  
  
class Playlist(TimestampMixin, Base):
  __tablename__ = "playlists"
  
  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(100))
  description: Mapped[str | None] = mapped_column(String(300))
  is_public: Mapped[bool] = mapped_column(default=True)
  
  owner_id: Mapped[int] = mapped_column(
    ForeignKey("users.id", ondelete="CASCADE"), index=True
  )
  owner: Mapped["User"] = relationship(back_populates="playlists")
  
  items: Mapped[list["PlaylistTrack"]] = relationship(
    back_populates="playlist",
    cascade="all, delete-orphan",
    order_by="PlaylistTrack.position"
  )
  
class PlaylistTrack(Base):
  """Relacion N-M con datos como posicion y fecha de adicion"""
  __tablename__ = "playlist_tracks"
  
  playlist_id: Mapped[int] = mapped_column(
    ForeignKey("playlists.id", ondelete="CASCADE"),
    primary_key=True
  )
  track_id: Mapped[int] = mapped_column(
    ForeignKey("tracks.id", ondelete="CASCADE"),
    primary_key=True
  )
  position: Mapped[int] = mapped_column(default=0)
  added_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True), server_default=func.now()
  )
  
  playlist: Mapped["Playlist"] = relationship(
    back_populates="items"
  )
  track: Mapped["Track"] = relationship(
    back_populates="playlist_entries"
  )