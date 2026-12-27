from typing import Literal
from pydantic import BaseModel, EmailStr, Field


Diet = Literal["veg", "jain", "eggetarian", "nonveg"]

City = Literal[
    "Bengaluru", "Mumbai", "Delhi",
    "Hyderabad", "Chennai", "Pune"
]


class UserProfile(BaseModel):
    city: City
    diet: Diet
    allergens: list[str] = Field(default_factory=list)
    budget: float = Field(default=500, gt=0, le=1000000)
    address: str = Field(default="", max_length=500)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)


class SignupRequest(UserProfile):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class TokenResponse(BaseModel):
    token: str
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
