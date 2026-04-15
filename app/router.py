from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID
from sqlalchemy.future import select
from app import crud, schemas, auth, models
from app.database import get_db
api_router = APIRouter()


@api_router.post("/register", response_model=schemas.UserOut, tags=["Authentication"])
async def register(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_user(db, user)

@api_router.post("/login", response_model=schemas.Token, tags=["Authentication"])
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.User).filter(models.User.username == form_data.username)
    )
    user = result.scalars().first()

    if not user or not auth.verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên đăng nhập hoặc mật khẩu không chính xác"
        )

    access_token = auth.create_access_token(data={"sub": user.username})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@api_router.get("/books", response_model=List[schemas.BookOut], tags=["Books"])
async def get_all_books(
    skip: int = 0, 
    limit: int = 20, 
    db: AsyncSession = Depends(get_db)
):
    return await crud.get_books(db, skip=skip, limit=limit)

@api_router.post("/books", response_model=schemas.BookOut, tags=["Books"])
async def add_new_book(
    book: schemas.BookCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user) # Chỉ admin/user đăng nhập mới được thêm
):
    return await crud.create_book(db, book)


@api_router.get("/authors", response_model=List[schemas.AuthorOut], tags=["Authors"])
async def get_all_authors(db: AsyncSession = Depends(get_db)):
    return await crud.get_authors(db)

@api_router.post("/authors", response_model=schemas.AuthorOut, tags=["Authors"])
async def add_new_author(
    author: schemas.AuthorCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return await crud.create_author(db, author)


@api_router.get("/cart", response_model=schemas.CartOut, tags=["Cart"])
async def view_my_cart(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):

    cart = await crud.get_user_cart(db, user_id=current_user.id)
    if not cart:
        raise HTTPException(status_code=404, detail="Giỏ hàng trống")
    return cart

@api_router.delete("/cart/item/{item_id}", tags=["Cart"])
async def remove_cart_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    success = await crud.delete_cart_item(db, item_id=item_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật phẩm")
    return {"message": "Đã xóa sản phẩm"}


@api_router.patch("/cart/item/{item_id}", tags=["Cart"])
async def update_cart_item_quantity(
    item_id: int,
    quantity: int, 
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if quantity <= 0:
        raise HTTPException(status_code=400, detail="Số lượng phải lớn hơn 0")
    
    updated_item = await crud.update_cart_item(db, item_id=item_id, quantity=quantity, user_id=current_user.id)
    if not updated_item:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật phẩm")
    return updated_item

@api_router.post("/cart/add", tags=["Cart"])
async def add_item_to_cart(
    item: schemas.CartItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return await crud.add_item_to_cart(db, user_id=current_user.id, item=item)

