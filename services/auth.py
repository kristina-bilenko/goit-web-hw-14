
from typing import Optional
from datetime import datetime, timedelta, timezone
import os

from jose import JWTError, jwt
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from db import get_db
from repository import users as repository_users


load_dotenv()


class Auth:
    """Provide authentication and token management functionality."""

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = "HS256"
    oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

    def verify_password(self, plain_password, hashed_password):
        """Verify a plain password against its hashed version.

        Args:
            plain_password: The password provided by the user.
            hashed_password: The stored hashed password.

        Returns:
            bool: True if the passwords match, otherwise False.
        """
        return self.pwd_context.verify(plain_password, hashed_password)

    def get_password_hash(self, password: str):
        """Hash a plain password.

        Args:
            password (str): The password to hash.

        Returns:
            str: The hashed password.
        """
        return self.pwd_context.hash(password)

    async def create_access_token(
        self, data: dict, expires_delta: Optional[float] = None
    ):
        """Create an access token with an expiration time.

        Args:
            data (dict): The payload data to encode in the token.
            expires_delta (Optional[float]): Token lifetime in seconds.
                Defaults to 15 minutes.

        Returns:
            str: The encoded JWT access token.
        """
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.now(timezone.utc) + timedelta(seconds=expires_delta)
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=15)

        to_encode.update({
            "iat": datetime.now(timezone.utc),
            "exp": expire,
            "scope": "access_token"
        })

        encoded_access_token = jwt.encode(
            to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM
        )
        return encoded_access_token

    async def create_refresh_token(
        self, data: dict, expires_delta: Optional[float] = None
    ):
        """Create a refresh token with an expiration time.

        Args:
            data (dict): The payload data to encode in the token.
            expires_delta (Optional[float]): Token lifetime in seconds.
                Defaults to 7 days.

        Returns:
            str: The encoded JWT refresh token.
        """
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.now(timezone.utc) + timedelta(seconds=expires_delta)
        else:
            expire = datetime.now(timezone.utc) + timedelta(days=7)

        to_encode.update({
            "iat": datetime.now(timezone.utc),
            "exp": expire,
            "scope": "refresh_token"
        })

        encoded_refresh_token = jwt.encode(
            to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM
        )
        return encoded_refresh_token

    async def decode_refresh_token(self, refresh_token: str):
        """Decode a refresh token and retrieve the user's email.

        Args:
            refresh_token (str): The JWT refresh token to decode.

        Returns:
            str: The email address stored in the token.

        Raises:
            HTTPException: If the token is invalid or has an incorrect scope.
        """
        try:
            payload = jwt.decode(
                refresh_token, self.SECRET_KEY, algorithms=[self.ALGORITHM]
            )

            if payload['scope'] == 'refresh_token':
                email = payload['sub']
                return email

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Invalid scope for token'
            )

        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Could not validate credentials'
            )

    async def get_current_user(
        self,
        token: str = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
    ):
        """Retrieve the authenticated user from an access token.

        Args:
            token (str): The JWT access token provided by the client.
            db (Session): The database session.

        Returns:
            User: The authenticated user.

        Raises:
            HTTPException: If the token is invalid or the user does not exist.
        """
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

        try:
            payload = jwt.decode(
                token, self.SECRET_KEY, algorithms=[self.ALGORITHM]
            )

            if payload['scope'] == 'access_token':
                email = payload["sub"]
                if email is None:
                    raise credentials_exception
            else:
                raise credentials_exception

        except JWTError:
            raise credentials_exception

        user = repository_users.get_user_by_email(email, db)

        if user is None:
            raise credentials_exception

        return user

    def create_email_token(self, data: dict):
        """Create an email verification token.

        Args:
            data (dict): The payload data to encode in the token.

        Returns:
            str: The encoded JWT email verification token.
        """
        to_encode = data.copy()
        now = datetime.now(timezone.utc)
        expire = now + timedelta(days=7)
        to_encode.update({"iat": now, "exp": expire})
        token = jwt.encode(to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM)
        return token

    async def get_email_from_token(self, token: str):
        """Decode an email verification token and retrieve the email address.

        Args:
            token (str): The JWT email verification token.

        Returns:
            str: The email address stored in the token.

        Raises:
            HTTPException: If the token is invalid or cannot be decoded.
        """
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=[self.ALGORITHM])
            email = payload["sub"]
            return email
        except JWTError as e:
            print(e)
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                                detail="Invalid token for email verification")


auth_service = Auth()
