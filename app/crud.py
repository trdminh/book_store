from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, joinedload
from app import models, schemas, auth
from uuid import UUID
from sqlalchemy import or_, select
async def add_item_to_cart(db: AsyncSession, user_id: UUID, item: schemas.CartItemCreate):
    result = await db.execute(select(models.Cart).where(models.Cart.user_id == user_id))
    cart = result.scalars().first()
    if not cart:
        cart = models.Cart(user_id=user_id)
        db.add(cart)
        await db.flush() 

    result = await db.execute(
        select(models.CartItem).where(
            models.CartItem.cart_id == cart.id, 
            models.CartItem.book_id == item.book_id
        )
    )
    existing_item = result.scalars().first()

    if existing_item:
        existing_item.quantity += item.quantity
    else:
        new_item = models.CartItem(
            cart_id=cart.id, 
            book_id=item.book_id, 
            quantity=item.quantity
        )
        db.add(new_item)

    try:
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise e

    return await get_user_cart(db, user_id)


async def create_user(db: AsyncSession, user: schemas.UserCreate):
    hashed_pw = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed_pw
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def create_author(db: AsyncSession, author: schemas.AuthorCreate):
    db_author = models.Author(**author.dict())
    db.add(db_author)
    await db.commit()
    await db.refresh(db_author)
    return db_author

async def get_authors(db: AsyncSession):
    result = await db.execute(select(models.Author))
    return result.scalars().all()


async def create_book(db: AsyncSession, book_in: schemas.BookCreate):
    new_book = models.Book(
        name=book_in.name,
        description=book_in.description,
        price=book_in.price,
        image=book_in.image
    )
    
    if book_in.author_ids:
        authors = await db.execute(select(models.Author).filter(models.Author.id.in_(book_in.author_ids)))
        new_book.authors = authors.scalars().all()
        
    if book_in.genre_ids:
        genres = await db.execute(select(models.Genre).filter(models.Genre.id.in_(book_in.genre_ids)))
        new_book.genres = genres.scalars().all()

    db.add(new_book)
    await db.commit()
    await db.refresh(new_book)
    return new_book

async def get_books(db: AsyncSession, skip: int = 0, limit: int = 20):
    result = await db.execute(
        select(models.Book)
        .options(selectinload(models.Book.authors), selectinload(models.Book.genres))
        .offset(skip).limit(limit)
    )
    return result.scalars().all()

async def delete_book(db: AsyncSession, book_id: str):
    result = await db.execute(select(models.Book).filter(models.Book.id == book_id))
    book = result.scalars().first()
    if book:
        await db.delete(book)
        await db.commit()
    return book

async def get_user_cart(db: AsyncSession, user_id: UUID):
    result = await db.execute(
        select(models.Cart)
        .options(
            joinedload(models.Cart.items) 
            .joinedload(models.CartItem.book) 
        )
        .where(models.Cart.user_id == user_id)
    )
    cart = result.unique().scalar_one_or_none()
    
    if cart:
        for item in cart.items:
            item.book_name = item.book.name
            item.book_price = item.book.price

        cart.total_price = sum(item.book.price * item.quantity for item in cart.items)
        
    return cart
async def search_books(db: AsyncSession, keyword: str, filter_type: str = "all"):
    query = select(models.Book).options(
        selectinload(models.Book.authors),
        selectinload(models.Book.genres)
    )

    conditions = []
    search_pattern = f"%{keyword}%"

    if filter_type == "name" or filter_type == "all":
        conditions.append(models.Book.name.ilike(search_pattern))
    
    if filter_type == "author" or filter_type == "all":
        query = query.join(models.Book.authors)
        conditions.append(models.Author.fullname.ilike(search_pattern))
        
    if filter_type == "genre" or filter_type == "all":
        query = query.join(models.Book.genres)
        conditions.append(models.Genre.name.ilike(search_pattern))

    if conditions:
        query = query.where(or_(*conditions)).distinct()

    result = await db.execute(query)
    return result.scalars().all()

async def update_cart_item(db: AsyncSession, item_id: int, quantity: int, user_id: str):
    query = select(models.CartItem).join(models.Cart).filter(
        models.CartItem.id == item_id,
        models.Cart.user_id == user_id
    )
    result = await db.execute(query)
    cart_item = result.scalars().first()

    if cart_item:
        cart_item.quantity = quantity
        await db.commit()
        await db.refresh(cart_item)
        return cart_item
    
    return None

async def delete_cart_item(db: AsyncSession, item_id: int, user_id: str):
    query = select(models.CartItem).join(models.Cart).filter(
        models.CartItem.id == item_id,
        models.Cart.user_id == user_id
    )
    result = await db.execute(query)
    cart_item = result.scalars().first()

    if cart_item:
        await db.delete(cart_item)
        await db.commit()
        return True
    
    return False