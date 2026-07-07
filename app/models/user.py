from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
  from app.models.playlist import Playlist
  
class User(TimestampMixin, Base):
  __tablename__ = "users"
  
  id: Mapped[str] = mapped_column(primary_key=True)
  email: Mapped[str] = mapped_column(
    String(225), unique=True, index=True
  )
  username: Mapped[str] = mapped_column(String(50), unique=True)
  hashed_password: Mapped[str] = mapped_column(String(255))
  is_active: Mapped[bool] = mapped_column(default=True)
  is_superuser: Mapped[bool] = mapped_column(default=False)
  
  playlists: Mapped[list["Playlist"]] = relationship(
    back_populates="owner", cascade="all, delete-orphan"
  )