from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models import Album, Artist
from app.repositories.base import BaseRepository


class ArtistRepository(BaseRepository[Artist]):
  model = Artist
  
  async def get_by_spotify_id(
    self, spotify_id: str
  ) -> Artist | None:
    result = await self.db.scalars(
      select(Artist).where(Artist.spotify_id == spotify_id)
    )
    return result.first()
  
  async def get_with_albums(self, artist_id: int) -> Artist | None:
    result = await self.db.scalars(
      select(Artist)
      .where(Artist.id == artist_id)
      .options(
        selectinload(Artist.albums).selectinload(Album.tracks)
      )
    )
    return result.first()
  
  async def search(
    self, query: str, *, limit: int = 20, offset: int = 0
  ) -> tuple[Sequence[Artist], int]:
    stmt = select(Artist).where(Artist.name.ilike(f"%{query}%"))
    total = await self.db.scalar(
      select(func.count()).select_from(stmt.subquery())
    )
    result = await self.db.scalars(
      stmt.order_by(Artist.popularity.desc())
      .limit(limit)
      .offset(offset)
    )
    return result.all(), total or 0