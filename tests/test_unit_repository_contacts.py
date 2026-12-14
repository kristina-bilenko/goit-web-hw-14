
import unittest
from unittest.mock import MagicMock

from sqlalchemy.orm import Session
from datetime import date, timedelta

from models import Contact, User
from schemas import ContactCreate, ContactUpdate, ContactPatch
from repository.contacts import (
    get_contacts,
    get_contact,
    get_upcoming_birthdays,
    create_contact,
    put_contact,
    patch_contact,
    remove_contact,
    search_contacts,
)


class TestContacts(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.session = MagicMock(spec=Session)
        self.user = User(id=1)

    async def test_get_contacts(self):
        contacts = [Contact(), Contact(), Contact()]
        self.session.scalars().all.return_value = contacts
        result = await get_contacts(skip=0, limit=10, user=self.user, db=self.session)
        self.assertEqual(result, contacts)

    async def test_get_contact_found(self):
        contact = Contact()
        self.session.scalar.return_value = contact
        result = await get_contact(contact_id=1, user=self.user, db=self.session)
        self.assertEqual(result, contact)

    async def test_get_contact_not_found(self):
        self.session.scalar.return_value = None
        result = await get_contact(contact_id=1, user=self.user, db=self.session)
        self.assertIsNone(result)

    async def test_get_upcoming_birthdays_found(self):
        today = date.today()
        body_1 = Contact(name="name", surname="surname", email="name@gmail.com", phone_number="+380000000001",
                         date_of_birth=date(2000, today.month, today.day), user_id=self.user.id)
        body_2 = Contact(name="name1", surname="surname", email="name1@gmail.com", phone_number="+380000000002",
                         date_of_birth=date(2006, today.month, today.day), user_id=self.user.id)
        contacts = [body_1, body_2]
        self.session.scalars().all.return_value = contacts
        result = await get_upcoming_birthdays(user=self.user, db=self.session)
        self.assertEqual(result, contacts)

    async def test_get_upcoming_birthdays_not_found(self):
        today = date.today()
        body_1 = Contact(name="name", surname="surname", email="name@gmail.com", phone_number="+380000000001",
                         date_of_birth=date(2000, today.month, today.day) + timedelta(days=8), user_id=self.user.id)
        body_2 = Contact(name="name1", surname="surname", email="name1@gmail.com", phone_number="+380000000002",
                         date_of_birth=date(2006, today.month, today.day) + timedelta(days=10), user_id=self.user.id)
        contacts = [body_1, body_2]
        self.session.scalars().all.return_value = contacts
        result = await get_upcoming_birthdays(user=self.user, db=self.session)
        self.assertEqual(result, [])

    async def test_create_contact(self):
        body = ContactCreate(name="name", surname="surname", email="name@gmail.com", phone_number="+380000000000", date_of_birth=date(2000, 5, 15))
        result = await create_contact(body=body, user=self.user, db=self.session)
        self.assertEqual(result.name, body.name)
        self.assertEqual(result.surname, body.surname)
        self.assertEqual(result.email, body.email)
        self.assertEqual(result.phone_number, body.phone_number)
        self.assertEqual(result.date_of_birth, body.date_of_birth)
        self.assertTrue(hasattr(result, "id"))

    async def test_remove_contact_found(self):
        contact = Contact()
        self.session.scalar.return_value = contact
        result = await remove_contact(contact_id=1, user=self.user, db=self.session)
        self.assertEqual(result, contact)

    async def test_remove_contact_not_found(self):
        self.session.scalar.return_value = None
        result = await remove_contact(contact_id=1, user=self.user, db=self.session)
        self.assertIsNone(result)

    async def test_put_contact_found(self):
        body = ContactUpdate(name="new name", surname="new surname", email="name@gmail.com", phone_number="+380000000000", date_of_birth=date(2000, 5, 15))
        contact = Contact()
        self.session.scalar.return_value = contact
        result = await put_contact(contact_id=1, body=body, user=self.user, db=self.session)
        self.assertEqual(result, contact)

    async def test_put_contact_not_found(self):
        body = ContactUpdate(name="new name", surname="new surname", email="name@gmail.com", phone_number="+380000000000", date_of_birth=date(2000, 5, 15))
        self.session.scalar.return_value = None
        result = await put_contact(contact_id=1, body=body, user=self.user, db=self.session)
        self.assertIsNone(result)

    async def test_patch_contact_found(self):
        body = ContactPatch(name="super new name")
        contact = Contact()
        self.session.scalar.return_value = contact
        result = await patch_contact(contact_id=1, body=body, user=self.user, db=self.session)
        self.assertEqual(result, contact)

    async def test_patch_contact_not_found(self):
        body = ContactPatch(name="super new name")
        self.session.scalar.return_value = None
        result = await patch_contact(contact_id=1, body=body, user=self.user, db=self.session)
        self.assertIsNone(result)

    async def test_search_contacts_found(self):
        body_1 = Contact(name="name", surname="surname", email="name@gmail.com", phone_number="+380000000001",
                         date_of_birth=date(2000, 5, 15), user_id=self.user.id)
        body_2 = Contact(name="name1", surname="surname", email="name1@gmail.com", phone_number="+380000000002",
                         date_of_birth=date(2006, 6, 25), user_id=self.user.id)
        contacts = [body_1, body_2]
        self.session.scalars().all.return_value = contacts
        result = await search_contacts(search="surname", user=self.user, db=self.session)
        self.assertEqual(result, contacts)

    async def test_search_contacts_not_found(self):
        self.session.scalars().all.return_value = []
        result = await search_contacts(search="surname1", user=self.user, db=self.session)
        self.assertEqual(result, [])

if __name__ == '__main__':
    unittest.main()
