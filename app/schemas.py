from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from typing import List, Optional
from datetime import datetime
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str  

class UserLogin(BaseModel):
    username: str
    password: str
class UserOut(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True 


class CartItemBase(BaseModel):
    book_id: UUID
    quantity: int = Field(..., gt=0, description="Số lượng phải lớn hơn 0")

class CartItemCreate(CartItemBase):
    pass

class CartItemUpdate(BaseModel):
    quantity: int = Field(..., gt=0) 

class CartItemOut(CartItemBase):
    id: int
    book_name: Optional[str] = None 
    book_price: Optional[float] = None

    class Config:
        from_attributes = True


class CartOut(BaseModel):
    id: UUID
    user_id: UUID
    items: List[CartItemOut] = []
    total_price: float = 0.0 

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    


class GenreBase(BaseModel):
    name: str

class GenreCreate(GenreBase):
    pass

class GenreOut(GenreBase):
    id: int
    class Config:
        from_attributes = True

class AuthorBase(BaseModel):
    fullname: str
    description: Optional[str] = None

class AuthorCreate(AuthorBase):
    pass

class AuthorOut(AuthorBase):
    id: UUID
    class Config:
        from_attributes = True

class BookBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    image: Optional[str] = None 

class BookCreate(BookBase):
    author_ids: List[UUID]
    genre_ids: List[int]

class BookOut(BookBase):
    id: UUID
    authors: List[AuthorOut] = []
    genres: List[GenreOut] = []

    class Config:
        from_attributes = True