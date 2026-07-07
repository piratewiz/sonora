from collections.abc import Sequence
from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

ModelT = TypeVar("ModelT", bound=Base)

class BaseRepository(Generic[ModelT]):
  model: type[ModelT]
  
  def __init__(self, db: AsyncSession) -> None:
    self.db = db
    
  async def get(self, obj_id: int) -> ModelT | None:
    return await self.db.get(self.model, obj_id)
  
  async def list(
    self, *, limit: int = 20, offset: int = 0
  ) -> tuple[Sequence[ModelT], int]:
    total = await self.db.scalar(
      select(func.count()).select_from(self.model)
    )
    result = await self.db.scalars(
      select(self.model).order_by(self.model.id).limit(limit).offset(offset)
    )
    return result.all(), total or 0
  
  async def add(self, obj: ModelT) -> ModelT:
    self.db.add(obj)
    await self.db.flush() # asigna el ID sin hacer commit
    await self.db.refresh(obj)
    return obj
  
  async def delete(self, obj: ModelT) -> None:
    await self.db.delete(obj)
    await self.db.flush()