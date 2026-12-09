from pydantic import BaseModel

class EmployeeCreate(BaseModel):
    name: str
    age: int
    salary: float
    designation: str


class ChatRequest(BaseModel):
    message: str