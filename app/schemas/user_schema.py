from pydantic import BaseModel, EmailStr
from app.models.user import UserRole

class UserCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    role: UserRole = UserRole.ALUNO

class UserResponse(BaseModel):
    id: int
    nome: str
    email: EmailStr
    role: str
    class Config:
        from_attributes = True