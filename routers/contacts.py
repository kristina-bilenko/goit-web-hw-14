
from typing import List

from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlalchemy.orm import Session
from fastapi_limiter.depends import RateLimiter

from db import get_db
from schemas import ContactCreate, ContactUpdate, ContactPatch, ContactResponse
from repository import contacts as repository_contacts
from models import User
from services.auth import auth_service

router = APIRouter(prefix='/contacts', tags=["contacts"])


@router.post("/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED, description='No more than 10 requests per minute',
             dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def create_contact(body: ContactCreate, db: Session = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    """
    Create a new contact for the current authenticated user.

    Args:
        body (ContactCreate): Data required to create a contact.
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Returns:
        Contact: The newly created contact.
    """
    return await repository_contacts.create_contact(body, current_user, db)


@router.get("/", response_model=List[ContactResponse], description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def read_contacts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db),
                        current_user: User = Depends(auth_service.get_current_user)):
    """
    Retrieve a paginated list of contacts belonging to the current user.

    Args:
        skip (int): Number of contacts to skip. Defaults to 0.
        limit (int): Maximum number of contacts to retrieve. Defaults to 100.
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Returns:
        List[ContactResponse]: List of the user's contacts.
    """
    contacts = await repository_contacts.get_contacts(skip, limit, current_user, db)
    return contacts


@router.get("/birthdays", response_model=List[ContactResponse])
async def read_upcoming_birthdays(db: Session = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    """
    Retrieve contacts whose birthdays are coming up within the next seven days.

    Args:
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Returns:
        List[ContactResponse]: List of contacts with upcoming birthdays.
    """
    contacts = await repository_contacts.get_upcoming_birthdays(current_user, db)
    return contacts


@router.get("/search", response_model=List[ContactResponse])
async def search_contacts(
    search: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """
    Search for contacts by name, surname, or email address.

    Args:
        search (str): Search query. Must contain at least one character.
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Returns:
        List[ContactResponse]: List of contacts matching the search query.
    """
    contacts = await repository_contacts.search_contacts(search, current_user, db)
    return contacts


@router.get("/{contact_id}", response_model=ContactResponse)
async def read_contact(contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    """
    Retrieve a specific contact by its ID.

    Args:
        contact_id (int): ID of the contact to retrieve.
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Raises:
        HTTPException: If the contact is not found.

    Returns:
        ContactResponse: The requested contact.
    """
    contact = await repository_contacts.get_contact(contact_id, current_user, db)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Сontact not found")
    return contact


@router.put("/{contact_id}", response_model=ContactResponse)
async def put_contact(body: ContactUpdate, contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    """
    Replace all fields of an existing contact.

    Args:
        body (ContactUpdate): New data for the contact.
        contact_id (int): ID of the contact to update.
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Raises:
        HTTPException: If the contact is not found.

    Returns:
        ContactResponse: The updated contact.
    """
    contact = await repository_contacts.put_contact(contact_id, body, current_user, db)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Сontact not found")
    return contact


@router.patch("/{contact_id}", response_model=ContactResponse)
async def patch_contact(body: ContactPatch, contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    """
    Partially update an existing contact.

    Args:
        body (ContactPatch): Fields to update.
        contact_id (int): ID of the contact to update.
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Raises:
        HTTPException: If the contact is not found.

    Returns:
        ContactResponse: The updated contact.
    """
    contact = await repository_contacts.patch_contact(contact_id, body, current_user, db)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Сontact not found")
    return contact


@router.delete("/{contact_id}", response_model=ContactResponse)
async def remove_contact(contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(auth_service.get_current_user)):
    """
    Delete a specific contact belonging to the current user.

    Args:
        contact_id (int): ID of the contact to delete.
        db (Session): Database session.
        current_user (User): Current authenticated user.

    Raises:
        HTTPException: If the contact is not found.

    Returns:
        ContactResponse: The deleted contact.
    """
    contact = await repository_contacts.remove_contact(contact_id, current_user, db)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Сontact not found")
    return contact
