from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request
)
from sqlalchemy import (
    select,
    func
)
from sqlalchemy.ext.asyncio import AsyncSession
import math

import schemas
from database import (
    get_db,
    MovieModel
)


router = APIRouter()


@router.get("/movies/", response_model=schemas.movies.MovieListResponseSchema)
async def get_movies(
    request: Request,
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=20)
):

    count_result = await db.execute(
        select(func.count()).select_from(MovieModel)
    )
    total_items = count_result.scalar_one()

    total_pages = math.ceil(total_items / per_page)

    offset = (page - 1) * per_page

    results = await db.execute(
        select(MovieModel)
        .order_by(MovieModel.id)
        .offset(offset)
        .limit(per_page)
    )

    movies = results.scalars().all()
    if not movies:
        raise HTTPException(status_code=404, detail="No movies found.")


    prev_page = None
    next_page = None

    if page > 1:
        prev_page = f"{request.url.path}?page={page - 1}&per_page={per_page}"

    if page < total_pages:
        next_page = f"{request.url.path}?page={page + 1}&per_page={per_page}"

    return {
        "movies": movies,
        "prev_page": prev_page,
        "next_page": next_page,
        "total_pages": total_pages,
        "total_items": total_items
    }


@router.get("/movies/{movie_id}/", response_model=schemas.movies.MovieDetailResponseSchema)
async def get_movie(movie_id: int, db: AsyncSession = Depends(get_db)):
    movie = await db.execute(select(MovieModel).where(MovieModel.id == movie_id))
    movie = movie.scalars().one_or_none()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie with the given ID was not found.")
    return movie
