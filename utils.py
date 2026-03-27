from main import page_based_pagination
import typing
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from middlewares import middleware, request_object
from database.models import Todo


class Paginator:

    def __init__(self, session: AsyncSession, query: Select, page: int, per_page: int):
        self.session = session
        self.query = query
        self.page = page
        self.per_page = per_page

        # doğru pagination mantığı
        self.limit = per_page
        self.offset = (page - 1) * per_page

        self.request = request_object.get()
        # current http request
        # /todos?page=10

        self.number_of_pages = 0
        self.next_page = ''
        self.previous_page = ''

    def _get_next_page(self) -> typing.Optional[str]:

        # If we have 5 pages and the user requests page 5 or more, we return None
        # If page is less than five, we add 1 to the page query parameter and return the new url
        # We have only 5 pages of data

        if self.page >= self.number_of_pages:
            return None

        # the url for next pages request
        url = self.request.url.include_query_params(page=self.page + 1)
        return str(url)

    def _get_previous_page(self) -> typing.Optional[str]:

        # The first page is 1, so if the user requested this page, there is no previous page
        # Also, if we have 5 pages and the user requested page 7 (of course, it is a user error)
        # we return nothing because page 6 is not a correct value
        # Otherwise we decrease one to the value of the page and return the new url

        if self.page <= 1:
            return None

        # the url for previous pages request
        url = self.request.url.include_query_params(page=self.page - 1)
        return str(url)

    async def get_response(self) -> dict:
        return {
            'count': await self._get_total_count(),
            'next_page': self._get_next_page(),
            'previous_page': self._get_previous_page(),
            'items': [
                todo for todo in await self.session.scalars(
                    self.query.order_by(Todo.id).limit(self.limit).offset(self.offset)
                )
            ]
        }

    def _get_number_of_pages(self, count: int) -> int:
        rest = count % self.per_page
        quotient = count // self.per_page
        return quotient if not rest else quotient + 1

    async def _get_total_count(self) -> int:
        count = await self.session.scalar(
            select(func.count()).select_from(self.query.subquery())
        )
        self.number_of_pages = self._get_number_of_pages(count)
        return count


async def paginate(session: AsyncSession, query: Select, page: int, per_page: int):
    paginator = Paginator(session, query, page, per_page)
    return await paginator.get_response()