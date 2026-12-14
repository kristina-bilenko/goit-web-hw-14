
import unittest
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from models import User
from schemas import UserModel
from repository.users import (
    get_user_by_email,
    create_user,
    update_token,
    confirmed_email,
    update_avatar,
)


class TestUsers(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.session = MagicMock(spec=Session)
        self.user = User(id=1)

    async def test_get_user_by_email_found(self):
        user = User(username="username", email="email@gmail.com", password="password")
        self.session.scalar.return_value = user
        email = "email@gmail.com"
        result = await get_user_by_email(email=email, db=self.session)
        self.assertEqual(result, user)

    async def test_get_user_by_email_not_found(self):
        self.session.scalar.return_value = None
        email = "email@gmail.com"
        result = await get_user_by_email(email=email, db=self.session)
        self.assertIsNone(result)

    @patch("repository.users.Gravatar")
    async def test_create_user(self, mock_gravatar):
        body = UserModel(username="username", email="email@gmail.com", password="password")
        mock_gravatar.return_value.get_image.return_value = "https://example.com/avatar.jpg"
        result = await create_user(body=body, db=self.session)
        self.assertEqual(result.username, body.username)
        self.assertEqual(result.email, body.email)
        self.assertEqual(result.password, body.password)
        self.assertEqual(result.avatar, "https://example.com/avatar.jpg")
        self.assertTrue(hasattr(result, "id"))

    async def test_update_token(self):
        token = "new_refresh_token"
        result = await update_token(user=self.user, token=token, db=self.session)
        self.assertEqual(self.user.refresh_token, token)
        self.assertIsNone(result)

    async def test_confirmed_email(self):
        user = User(email="email@gmail.com", confirmed=False)
        email = "email@gmail.com"
        self.session.scalar.return_value = user
        result = await confirmed_email(email=email, db=self.session)
        self.assertTrue(user.confirmed)
        self.assertIsNone(result)

    async def test_update_avatar(self):
        user = User(email="email@gmail.com", avatar=None)
        email = "email@gmail.com"
        url = "https://example.com/avatar.jpg"
        self.session.scalar.return_value = user
        result = await update_avatar(email=email, url=url, db=self.session)
        self.assertEqual(result.avatar, url)
        self.assertEqual(result, user)


if __name__ == '__main__':
    unittest.main()
