from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from psycopg import Connection
from psycopg.rows import DictRow


def get_conn(request: Request) -> Iterator[Connection[DictRow]]:
    with request.app.state.pool.connection() as conn:
        yield conn


ConnDep = Annotated[Connection[DictRow], Depends(get_conn, scope="function")]
