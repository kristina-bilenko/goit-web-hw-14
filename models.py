
from sqlalchemy import Column, Integer, String, Date, ForeignKey, DateTime, Boolean, func
from sqlalchemy.orm import relationship
from db import Base


class Contact(Base):
    """Represent a contact stored in the contacts database table.

    Stores personal information about a contact, including their name,
    surname, email, phone number, date of birth, and additional data.

    Each contact can be associated with a user through the user_id
    foreign key.
    """

    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    surname = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False, unique=True)
    phone_number = Column(String(50), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    additional_data = Column(String(250))
    user_id = Column('user_id', ForeignKey('users.id', ondelete='CASCADE'), default=None)
    user = relationship('User', backref="contacts")


class User(Base):
    """Represent a registered user stored in the users database table.

    Stores user account information, including username, email,
    password, account creation date, avatar, refresh token,
    and email confirmation status.
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50))
    email = Column(String(250), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    created_at = Column('created_at', DateTime, default=func.now())
    avatar = Column(String(255), nullable=True)
    refresh_token = Column(String(255), nullable=True)
    confirmed = Column(Boolean, default=False)
