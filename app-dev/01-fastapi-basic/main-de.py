##------------------------fastapi/2/4.요청 데이터와 검증 - 기본 실습 목차---------------------##
# 4-1. 도서 등록 API                  → BookCreate, create_book (POST /books)
# 4-2. 검증 규칙 강화                  → BookCreate의 제목·저자 길이, 출판연도 범위
# 4-3. 응답 모델과 상태 코드           → BookResponse에 id 추가, create_book의 201 응답
# 4-4. 404 오류 처리                   → list_books의 응답 모델, read_book의 404 응답
# 4-5. 선택 필드와 중첩 모델           → Publisher, BookCreate의 tags와 publisher
# 4-6. 중복 등록 방지와 커스텀 검증    → strip_title의 공백 검사, create_book의 중복 확인
#
# 모델 선언 순서: Publisher → BookCreate → BookResponse
# 제목 검색·저자 필터·페이지네이션은 1번 문서에서 만든 조회 API다.

##------------------------fastapi/공통.모듈 가져오기---------------------##
from dbm import error

from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from fastapi.staticfiles import StaticFiles
##------------------------fastapi/1/2-2.최소 코드 작성---------------------##
app = FastAPI()
##------------------------fastapi/1/6-0.정적 파일 제공 설정---------------------##
app.mount("/static", StaticFiles(directory="static"), name="static")

##------------------------fastapi/1/4.공통 준비 데이터---------------------##
books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021, "tags": [], "publisher": None},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023, "tags": [], "publisher": None},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022, "tags": [], "publisher": None},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020, "tags": [], "publisher": None},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024, "tags": [], "publisher": None},
]

##------------------------fastapi/2/1-2.Pydantic이 맡는 일---------------------##
class Book(BaseModel):
    title: str
    year: int
    author: str

##------------------------fastapi/2/4-5.선택 필드와 중첩 모델 - 출판사 모델---------------------##
class Publisher(BaseModel):
    name: str
    city: str = "서울"

##------------------------fastapi/2/4-1.도서 등록 API - 요청 모델---------------------##
class BookCreate(BaseModel):
    ##------------------------fastapi/2/4-2.검증 규칙 강화---------------------##
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100) 

    ##------------------------fastapi/2/4-5.선택 필드와 중첩 모델 - 태그와 출판사---------------------##
    tags: list[str] = Field(default_factory=list)
    publisher: Publisher | None = None #Punlisher의 값이 없으면(none), None으로 처리, -|는 선택 필드임을 의미

    ##------------------------fastapi/2/4-6.중복 등록 방지와 커스텀 검증 - 공백 제목 검사---------------------##
    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v

##------------------------fastapi/2/4-3.응답 모델과 상태 코드 - 응답 모델---------------------##
class BookResponse(BookCreate):
    id: int


class ReviewCreate(BaseModel):
    book_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=200)


class ReviewResponse(ReviewCreate):
    id: int


reviews: list[ReviewResponse] = []

##------------------------fastapi/1/2-2.최소 코드 작성 - 기본 응답---------------------##
@app.get("/")
def read_root():
    return {"message": "FastAPI 첫 서버"}


##------------------------fastapi/1/4-1.서버 상태·정보 엔드포인트 - 상태---------------------##
@app.get("/health")
def health():
    return {"status": "ok"}


##------------------------fastapi/1/4-1.서버 상태·정보 엔드포인트 - 정보---------------------##
@app.get("/info")
def info():
    return {"name": "도서 관리 API", "version": "0.2.0"}


##------------------------fastapi/1/4-2.도서 전체 목록 조회 및 2/4-4.목록 응답 모델---------------------##
@app.get("/books", response_model=list[BookResponse])
def list_books():
    return books

##------------------------fastapi/2/4-1.도서 등록 API---------------------##
##------------------------fastapi/2/4-3.응답 모델과 상태 코드---------------------##
@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate):
    ##------------------------fastapi/2/4-6.중복 등록 방지와 커스텀 검증 - 중복 제목 검사---------------------##
    for b in books:
        if b["title"] == book.title:
            raise HTTPException(status_code=409, detail="이미 등록된 도서입니다")
    ##------------------------fastapi/2/4-1.도서 등록 API - ID 발급과 저장---------------------##
    new_id = max([b["id"] for b in books], default=0) + 1
    new_book = {"id": new_id, **book.model_dump()}
    books.append(new_book)
    return new_book


##------------------------fastapi/1/4-4.제목 검색 (쿼리 파라미터)---------------------##
# /books/search, /books/filter, /books/page를 /books/{book_id}보다 먼저 등록한다.
@app.get("/books/search")
def search_books(keyword: str = ""):
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]

##------------------------fastapi/1/4-4.제목 검색 - 반복문 연습 코드---------------------##
# result = []
# for b in books:
#     if keyword in b["title"]:
#         result.append(b)


##------------------------fastapi/1/4-5.저자 필터와 연도 정렬---------------------##
@app.get("/books/filter")
def filter_books(author: str = "", sort: str = ""):
    result = books
    if author:
        result = [b for b in result if b["author"] == author]
    if sort == "year":
        result = sorted(result, key=lambda b: b["year"])
    return result


##------------------------fastapi/1/4-6.페이지네이션---------------------##
@app.get("/books/page")
def page_books(skip: int = 0, limit: int = 2):
    return books[skip: skip + limit]


##------------------------fastapi/1/4-3.도서 단건 조회 및 2/4-4.404 오류 처리---------------------##
@app.get("/books/{book_id}", response_model=BookResponse)
def read_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    # return {error: "not found"}
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100)
    tags: list[str] = Field(default_factory=list)
    publisher: Publisher | None = None


@app.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(review: ReviewCreate):
    if not any(book["id"] == review.book_id for book in books):
        raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")

    review_id = max((saved_review.id for saved_review in reviews), default=0) + 1
    saved_review = ReviewResponse(id=review_id, **review.model_dump())
    reviews.append(saved_review)
    return saved_review


@app.get("/books/{book_id}/reviews", response_model=list[ReviewResponse])
async def list_reviews(book_id: int):
    if not any(book["id"] == book_id for book in books):
        raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")

    return [review for review in reviews if review.book_id == book_id]


import asyncio
import time

# 정상적인 비동기 처리 async def + wait
@app.get("/slow-async")
async def slow_async():
    await asyncio.sleep(3)
    return {"type": "async", "message": "3초 대기 완료"}

# 비동기 대상을 지정하지 않은 코드 (await 없이 time.sleep 사용) → 블로킹 발생
@app.get("/slow-block")
async def slow_block():
    time.sleep(3)
    return {"type": "block", "message": "3초 대기 완료"}


import httpx

@app.get("/weather/raw")
async def weather_raw():
    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": 36.8,
                "longitude": 127.1,
                "current": "temperature_2m",
            },
        )
        return response.json()