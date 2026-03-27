from sqlalchemy.orm import remote
from sqlalchemy import select
from sqlalchemy.sql.functions import session_user
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import FastAPI, Depends, Query
from database.db import init_db, get_session
from database.models import Todo
from contextlib import asynccontextmanager
from schemas import TodoSchema, PaginatedResponse
from typing import List
from sqlalchemy import select, func, Select
from database.seed import seed_todos
from middlewares import middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await seed_todos(500) #add data
    yield   

app = FastAPI(lifespan=lifespan, middleware=middleware)


# limit & offset pagination

@app.get("/todos-limit-offset", response_model=List[TodoSchema])
async def main_todos(
    session: AsyncSession = Depends(get_session),
    limit: int = Query(100, ge=0),
    offset: int = Query(100, ge=0)
):

    result = await session.execute(
        select(Todo).limit(limit).offset(offset)
    )
    
    return result.scalars().all()

# #with pagination schema
# @app.get('/todos', response_model=PaginatedResponse[TodoSchema])
# async def get_todos(
#         session: AsyncSession = Depends(get_session),
#         limit: int = Query(100, ge=0),
#         offset: int = Query(0, ge=0)
# ):
#     result = await session.execute(
#         select(Todo).limit(limit).offset(offset)
#     )

#     return result.scalars().all()



# with pagination helper
async def paginate(session: AsyncSession, query: Select, limit: int, offset: int) -> dict:

    total = await session.scalar(
        select(func.count()).select_from(query.subquery())
    )
    # SELECT COUNT(*) FROM (SELECT * FROM todos) AS anon


    #returns items
    items = await session.scalars(
        query.order_by(Todo.id).limit(limit).offset(offset) 
        #MSSQL requires an order_by when using an OFFSET or a non-simple LIMIT clause
    )

    return {
        "count": total,
        "items": items.all()
    }


@app.get("/todos-paginate", response_model=PaginatedResponse[TodoSchema])
async def get_todos(
    session: AsyncSession = Depends(get_session),
    limit: int = Query(100, ge=0),
    offset: int = Query(0, ge=0)
):
    return await paginate(session, select(Todo), limit, offset)

#page based pangination
@app.get("/todos-page-based-pagination", response_model=PaginatedResponse[TodoSchema])
async def page_based_pagination(
    session: AsyncSession = Depends(get_session),  # ← eksikti
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1)
):
    limit = per_page #show 10 items per page
    offset = (page - 1) * per_page  
    #while getting 3rd page -> 2*10=20 start from 21. item
    #this means skip firs 20 item which means page1 + page2 

    return await paginate(session, select(Todo), limit, offset)


from utils import paginate

@app.get("/v2/todos-page-based-pagination", response_model=PaginatedResponse[TodoSchema])
async def page_based_pagination(
    session: AsyncSession = Depends(get_session),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1)
):
    return await paginate(session, select(Todo), page, per_page)