from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .models import SourceType, ItemStatus, SummaryType

class ItemBase(BaseModel):
    source_url: str
    source_type: SourceType = SourceType.YOUTUBE

class ItemCreate(ItemBase):
    pass

class ItemResponse(ItemBase):
    id: int
    title: Optional[str] = None
    author: Optional[str] = None
    duration: Optional[int] = None
    status: ItemStatus
    created_at: datetime
    
    class Config:
        from_attributes = True

class SummaryResponse(BaseModel):
    id: int
    summary_type: SummaryType
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

class ItemDetail(ItemResponse):
    summaries: List[SummaryResponse] = []
    transcript: Optional[str] = None
