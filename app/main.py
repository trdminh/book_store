from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.router import api_router
from app.config import settings
from fastapi import FastAPI, Request, Depends, Query
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles 
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db 
from app import crud, models
app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)
templates = Jinja2Templates(directory="app/template")
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


app.include_router(api_router, prefix=settings.API_V1_PREFIX)

@app.get("/")
async def root(request: Request, db: AsyncSession = Depends(get_db)):
    books = await crud.get_books(db, skip=0, limit=10)
    
    return templates.TemplateResponse(
        "main_page.html", 
        {
            "request": request, 
            "books": books, 
            "keyword": "",      
            "filter_type": "all" 
        }
    )


@app.get("/search")
async def search_page(
    request: Request, 
    q: str = Query("", alias="q"), 
    t: str = Query("all", alias="t"), 
    db: AsyncSession = Depends(get_db)
):

    books = await crud.search_books(db, keyword=q, filter_type=t)
    
    return templates.TemplateResponse(
        "main_page.html", 
        {
            "request": request, 
            "books": books, 
            "keyword": q, 
            "filter_type": t
        }
    )
    
@app.get("/login", tags=["UI"])
async def get_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/cart", tags=["UI"])
async def get_cart_page(request: Request):
    return templates.TemplateResponse("cart.html", {"request": request})

@app.get("/register", tags=["UI"])
async def get_register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})