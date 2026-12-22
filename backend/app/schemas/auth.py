from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ConfigDict


DietType = Literal["veg", "jain", "eggetarian", "nonveg"]

CityType = Literal[
    "Hyderabad",
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Chennai",
    "Pune"
]


class ProfileBase(BaseModel):

    city: CityType

    diet: DietType = "veg"

    allergens: list[str] = Field(default_factory=list)

    budget: int = Field(default=500, gt=0)


class RegisterRequest(ProfileBase):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: str = Field(min_length=8, max_length=128)

    address: str = Field(default="", max_length=500)

    latitude: float | None = Field(default=None, ge=-90, le=90)

    longitude: float | None = Field(default=None, ge=-180, le=180)


class LoginRequest(BaseModel):

    email: EmailStr

    password: str = Field(min_length=1, max_length=128)


class EvalTokenRequest(ProfileBase):
    pass


class TokenResponse(BaseModel):

    token: str

    token_type: str = "bearer"




class UserResponse(ProfileBase):

    model_config = ConfigDict(from_attributes=True)

    id: str

    name: str

    email: EmailStr

    address: str

    latitude: float | None

    longitude: float | None

class ProfileUpdateRequest(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    city: CityType | None = None

    address: str | None = Field(
        default=None,
        max_length=500
    )

    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )

    diet: DietType | None = None

    allergens: list[str] | None = None

    budget: int | None = Field(
        default=None,
        gt=0
    )
