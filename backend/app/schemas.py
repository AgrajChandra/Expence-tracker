from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from typing import Literal


class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)


class CategoryRead(CategoryBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExpenseBase(BaseModel):
    amount: float = Field(gt=0)
    type: Literal["INCOME", "EXPENSE"]
    occurred_at: datetime
    note: Optional[str] = None
    category_id: Optional[int] = None


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    type: Optional[Literal["INCOME", "EXPENSE"]] = None
    occurred_at: Optional[datetime] = None
    note: Optional[str] = None
    category_id: Optional[int] = None


class ExpenseRead(ExpenseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Paginated(BaseModel):
    total: int
    page: int
    page_size: int

