
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class ContactBase(BaseModel):
    """Define the common fields for contact data.

    Contains the basic information shared by contact creation,
    update, and response schemas.
    """

    name: str
    surname: str
    email: EmailStr
    phone_number: str
    date_of_birth: date
    additional_data: Optional[str] = None


class ContactCreate(ContactBase):
    """Define the data required to create a new contact."""
    pass


class ContactUpdate(ContactBase):
    """Define the data required to update an existing contact."""
    pass


class ContactPatch(BaseModel):
    """Define optional fields for partially updating a contact.

    All fields are optional, allowing the client to update
    only the specified contact information.
    """

    name: Optional[str] = None
    surname: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    date_of_birth: Optional[date] = None
    additional_data: Optional[str] = None


class ContactResponse(ContactBase):
    """Define the contact data returned by the API.

    Includes all common contact fields and the contact ID.
    """

    id: int


class UserModel(BaseModel):
    """Define the data required for user registration.

    Validates the username, email address, and password,
    including length constraints for username and password.
    """

    username: str = Field(min_length=5, max_length=16)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserDb(BaseModel):
    """Define the user data retrieved from the database.

    Supports creating a Pydantic model from an ORM object
    through the from_attributes configuration.
    """

    id: int
    username: str
    email: EmailStr
    created_at: datetime
    avatar: str | None = None

    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    """Define the response returned after user registration.

    Contains the created user's data and a descriptive message.
    """

    user: UserDb
    detail: str = "User successfully created"


class TokenModel(BaseModel):
    """Define the authentication tokens returned by the API.

    Contains the access token, refresh token, and token type.
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RequestEmail(BaseModel):
    """Define the request data for sending an email verification message."""

    email: EmailStr
