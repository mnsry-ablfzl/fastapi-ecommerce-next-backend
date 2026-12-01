from typing import Optional

from pydantic import BaseModel, ConfigDict

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class CategoryUpdate(BaseModel):
    id: int
    name: Optional[str] = None
    descroption: Optional[str] = None

class CategoryRead(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    model = ConfigDict(
        from_attributes=True,
        exclude_none=True
    )