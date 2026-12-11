from pydantic import BaseModel, Field, ValidationError


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100)


# (1) 정상 생성과 값 꺼내기
book = BookCreate(title="파이썬 입문", author="김철수", year=2021)
print("1:", book)
print("2:", book.title, book.year)

# (2) 자동 변환: 문자열 "2023"을 정수로 바꿔 저장한다
book2 = BookCreate(title="FastAPI 실전", author="이영희", year="2023")
print("3:", book2.year, type(book2.year))

# (3) 모델 -> 딕셔너리, 딕셔너리 -> 모델
print("4:", book.model_dump())
book3 = BookCreate.model_validate({"title": "새 책", "author": "홍길동", "year": 2024})
print("5:", book3)

# (4) 검증 실패: 오류를 모두 모아 ValidationError 하나로 던진다
try:
    BookCreate(title="", author="홍길동", year="abc")
except ValidationError as e:
    print("6:", e.error_count(), "개 오류")
    for err in e.errors():
        print("  ", err["type"], err["loc"], err["msg"])


# (5) 모델의 리스트: 여러 권을 한 번에 받는 모델
class BookBatch(BaseModel):
    books: list[BookCreate]


batch = BookBatch(books=[
    {"title": "책 A", "author": "가", "year": 2020},
    {"title": "책 B", "author": "나", "year": "2021"},
])
print("7:", type(batch.books[0]).__name__, batch.books[1].year)

try:
    BookBatch(books=[
        {"title": "책 A", "author": "가", "year": 2020},
        {"title": "책 B", "author": "나", "year": 1800},
        {"title": "", "author": "다", "year": 2022},
    ])
except ValidationError as e:
    for err in e.errors():
        print("8:", err["type"], err["loc"])
