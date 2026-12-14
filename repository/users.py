
from sqlalchemy import select

from libgravatar import Gravatar
from sqlalchemy.orm import Session

from models import User
from schemas import UserModel


async def get_user_by_email(email: str, db: Session) -> User | None:
    """
    Retrieve a user by their email address.

    Args:
        email (str): Email address of the user.
        db (Session): Database session.

    Returns:
        User | None: The user if found, otherwise None.
    """
    return db.scalar(select(User).where(User.email == email))


async def create_user(body: UserModel, db: Session) -> User:
    """
    Create a new user and generate their Gravatar avatar URL.

    Args:
        body (UserModel): User registration data.
        db (Session): Database session.

    Returns:
        User: The newly created user.
    """
    avatar = None

    try:
        g = Gravatar(body.email)
        avatar = g.get_image()
    except Exception as e:
        print(e)

    new_user = User(
        username=body.username,
        email=body.email,
        password=body.password,
        avatar=avatar
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


async def update_token(user: User, token: str | None, db: Session) -> None:
    """
    Update the refresh token of a user.

    Args:
        user (User): User whose refresh token should be updated.
        token (str | None): New refresh token, or None to remove the existing token.
        db (Session): Database session.

    Returns:
        None: This function does not return a value.
    """
    user.refresh_token = token
    db.commit()


async def confirmed_email(email: str, db: Session) -> None:
    """
    Mark a user's email address as confirmed.

    Args:
        email (str): Email address of the user.
        db (Session): Database session.

    Returns:
        None: This function does not return a value.
    """
    user = await get_user_by_email(email, db)
    user.confirmed = True
    db.commit()


async def update_avatar(email, url: str, db: Session) -> User:
    """
    Update the avatar URL of a user.

    Args:
        email (str): Email address of the user.
        url (str): New avatar URL.
        db (Session): Database session.

    Returns:
        User: The updated user.
    """
    user = await get_user_by_email(email, db)
    user.avatar = url
    db.commit()
    return user
