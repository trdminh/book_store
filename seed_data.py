import asyncio
import uuid
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.database import AsyncSessionLocal, engine, Base
from app import models, auth

async def seed_data():
    # Đảm bảo bảng đã tồn tại
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # 1. Tạo User Admin (Check theo username)
            admin_check = await db.execute(select(models.User).where(models.User.username == "admin"))
            admin_user = admin_check.scalars().first()
            if not admin_user:
                admin_user = models.User(
                    id=uuid.uuid4(),
                    username="admin",
                    email="admin@admin.com",
                    password=auth.get_password_hash("admin"),
                )
                db.add(admin_user)

            # 2. Tạo Thể loại (Check theo name)
            async def get_or_create_genre(name: str):
                res = await db.execute(select(models.Genre).where(models.Genre.name == name))
                genre = res.scalars().first()
                if not genre:
                    genre = models.Genre(id=uuid.uuid4(), name=name)
                    db.add(genre)
                return genre

            # 3. Tạo Tác giả (Check theo fullname)
            async def get_or_create_author(fullname: str, description: str):
                res = await db.execute(select(models.Author).where(models.Author.fullname == fullname))
                author = res.scalars().first()
                if not author:
                    author = models.Author(id=uuid.uuid4(), fullname=fullname, description=description)
                    db.add(author)
                return author


            async def create_book_if_not_exists(name: str, description: str, price: float, image: str, 
                                               authors_list: list, genres_list: list):
                res = await db.execute(select(models.Book).where(models.Book.name == name))
                book = res.scalars().first()
                if not book:
                    book = models.Book(
                        id=uuid.uuid4(),
                        name=name,
                        description=description,
                        price=price,
                        image=image
                    )
                    book.authors.extend(authors_list)
                    book.genres.extend(genres_list)
                    db.add(book)
                return book
            fantasy = await get_or_create_genre("Fantasy")
            classic = await get_or_create_genre("Kinh điển")
            novel = await get_or_create_genre("Tiểu thuyết")
            detective = await get_or_create_genre("Trinh thám")
            horror = await get_or_create_genre("Kinh dị")
            philosophy = await get_or_create_genre("Triết học")
            history = await get_or_create_genre("Lịch sử")
            inspirational = await get_or_create_genre("Truyền cảm hứng")
            science = await get_or_create_genre("Khoa học")
            history_genre = await get_or_create_genre("Lịch sử") # Đã có ở trên nhưng gọi lại cho chắc

            comedy = await get_or_create_genre("Hài hước")

            physics = await get_or_create_genre("Vật lý")
            astronomy = await get_or_create_genre("Thiên văn học")
            satire = await get_or_create_genre("Trào phúng")

            # 2. Tạo tác giả Vũ Trọng Phụng
            author_vtp = await get_or_create_author(
                "Vũ Trọng Phụng", 
                "Vũ Trọng Phụng là một nhà văn, nhà báo nổi tiếng của Việt Nam vào đầu thế kỷ 20, được mệnh danh là 'ông vua phóng sự đất Bắc' với phong cách trào phúng, hiện thực sắc sảo."
            )

            # 3. Thêm cuốn sách "Số đỏ"
            await create_book_if_not_exists(
                name="Số đỏ",
                description="Tác phẩm trào phúng kinh điển xoay quanh cuộc đời của Xuân Tóc Đỏ và sự 'âu hóa' rởm đời của xã hội thượng lưu Hà Nội những năm 1930. Một bức tranh hiện thực đầy châm biếm về sự lố lăng của xã hội thời bấy giờ.",
                price=95000.0,
                image="https://images-na.ssl-images-amazon.com/images/S/compressed.photo.goodreads.com/books/1597501299i/54955055.jpg", # Thay bằng link ảnh thực tế
                authors_list=[author_vtp],
                # Gắn vào các thể loại: Văn học VN, Trào phúng và Tiểu thuyết
                genres_list=[satire, novel] 
            )
            await db.commit()
            print("--- Kiểm tra và cập nhật dữ liệu hoàn tất! ---")

        except Exception as e:
            await db.rollback()
            print(f"Lỗi khi seed data: {e}")

if __name__ == "__main__":
    asyncio.run(seed_data())