from pydantic import BaseModel, ValidationError


# (1) 타입 힌트만 적은 일반 클래스
class PlainBook:
    def __init__(self, title: str, year: int):
        self.title = title
        self.year = year


plain = PlainBook(title=123, year="abc")
print("1:", plain.title, plain.year)
#실제로 값이 어떻게 되는지 봐야 함.

try:
    print(plain.year + 1)
except TypeError as e:
    print("2:", e)


# (2) 같은 필드를 Pydantic 모델로
class Book(BaseModel):
    title: str
    year: int


try:
    Book(title=123, year="abc")
except ValidationError as e:
    print("3:", e.error_count(), "개 오류")
    for err in e.errors():
        print("  ", err["type"], err["loc"])
