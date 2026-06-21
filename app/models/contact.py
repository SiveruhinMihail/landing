from pydantic import BaseModel, Field, EmailStr

class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., pattern=r'^\+?[\d\s\-\(\)]{6,20}$')
    email: EmailStr
    comment: str = Field(..., min_length=10, max_length=1000)

class ContactResponse(BaseModel):
    message: str
    contact_id: int