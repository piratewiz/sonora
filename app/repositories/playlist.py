from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models import Playlist, PlaylistTrack, Track
from app.repositories.base import BaseRepository


class PlaylistRepository(BaseRepository[Playlist]):
  model = Playlist
  
  async def get_with_items(
    self, playlist_id: int
  ) -> Playlist | None:
    result = await self.db.scalars(
      select(Playlist)
      .where(Playlist.id == playlist_id)
      .options(
        selectinload(Playlist.items)
        .selectinload(PlaylistTrack.track)
        .selectinload(Track.artists)
      )
    )
    return result.first()
  
  async def list_by_owner(
    self, owner_id: int, *, limit: int = 20, offset:int = 0
  ) -> tuple[Sequence[Playlist], int]:
    stmt = select(Playlist).where(Playlist.owner_id == owner_id)
    total = await self.db.scalar(
      select(func.count()).select_from(stmt.subquery())
    )
    result = await self.db.scalars(
      stmt.order_by(Playlist.created_at.desc())
      .limit(limit)
      .offset(offset)
    )
    return result.all(), total or 0
  
  async def get_item(
    self, playlist_id: int, track_id: int
  ) -> Playlist | None:
    return await self.db.get(
      PlaylistTrack, (playlist_id, track_id)
    )
    
  async def next_position(self, playlist_id: int) -> int:
    current = await self.db.scalar(
      select(func.max(PlaylistTrack.position)).where(
        PlaylistTrack.playlist_id == playlist_id
      )
    )
    return (current or 0) + 1