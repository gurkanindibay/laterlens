from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from .database import get_db, engine, Base
from .models import Item, ItemStatus, SourceType
from .schemas import ItemCreate, ItemResponse, ItemDetail
from .services.workflow import process_youtube_item

app = FastAPI(title="LaterLens API", version="0.1.0")

@app.get("/")
async def root():
    return {"message": "Welcome to LaterLens API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/items/", response_model=ItemResponse)
async def create_item(item: ItemCreate, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    # Check if already exists
    result = await db.execute(select(Item).where(Item.source_url == item.source_url))
    existing_item = result.scalar_one_or_none()
    if existing_item:
        return existing_item

    new_item = Item(
        source_url=item.source_url,
        source_type=item.source_type,
        status=ItemStatus.PENDING
    )
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)

    if new_item.source_type == SourceType.YOUTUBE:
        background_tasks.add_task(process_youtube_item, new_item.id)

    return new_item

@app.get("/items/", response_model=List[ItemResponse])
async def list_items(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item).offset(skip).limit(limit).order_by(Item.created_at.desc()))
    items = result.scalars().all()
    return items

@app.get("/items/{item_id}", response_model=ItemDetail)
async def get_item(item_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Eager load summaries? SQLAlchemy async relationship loading is tricky.
    # We might need to use select options or explicit query.
    # For now, let's rely on lazy loading failing in async or explicit join.
    # Actually, lazy loading doesn't work in async. We need selectinload.
    
    # Let's re-query with options
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(Item).options(selectinload(Item.summaries)).where(Item.id == item_id)
    )
    item = result.scalar_one_or_none()
    
    return item

