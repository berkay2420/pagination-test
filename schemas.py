
from datetime import datetime
from typing import Optional, List, TypeVar, Generic
from pydantic import BaseModel, Field, AnyHttpUrl
from pydantic.generics import GenericModel

T = TypeVar("T")


class TodoSchema(BaseModel):
    id: int
    name: str
    description: Optional[str]
    done: bool
    created_at: datetime

#schema for showing paginated response information
class PaginatedResponse(GenericModel, Generic[T]):
    count: int = Field(description='Number of total items')
    items: List[T] = Field(description='List of items returned in a paginated response')
    next_page: Optional[AnyHttpUrl] = Field(None, description='url of the next page if it exists')
    previous_page: Optional[AnyHttpUrl] = Field(None, description='url of the previous page if it exists')