# validators/schema_validator.py
# Pydantic models for each JSONPlaceholder endpoint
# These serve as the "contract" — if the API returns data that
# doesn't match these models, we catch it immediately

from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional


# ── /posts ────────────────────────────────────────────────────

class Post(BaseModel):
    userId: int
    id:     int
    title:  str
    body:   str

    @field_validator("title", "body")
    @classmethod
    def must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field must not be empty or whitespace")
        return v

    @field_validator("userId", "id")
    @classmethod
    def must_be_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError(f"ID must be positive, got {v}")
        return v


# ── /users ────────────────────────────────────────────────────

class GeoLocation(BaseModel):
    lat: str
    lng: str


class Address(BaseModel):
    street:  str
    suite:   str
    city:    str
    zipcode: str
    geo:     GeoLocation


class Company(BaseModel):
    name:        str
    catchPhrase: str
    bs:          str


class User(BaseModel):
    id:       int
    name:     str
    username: str
    email:    str        # not using EmailStr to avoid extra dep
    address:  Address
    phone:    str
    website:  str
    company:  Company

    @field_validator("email")
    @classmethod
    def email_must_contain_at(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError(f"Invalid email: {v}")
        return v

    @field_validator("name", "username")
    @classmethod
    def must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Name/username must not be empty")
        return v


# ── /comments ────────────────────────────────────────────────

class Comment(BaseModel):
    postId: int
    id:     int
    name:   str
    email:  str
    body:   str

    @field_validator("email")
    @classmethod
    def email_must_contain_at(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError(f"Invalid email in comment: {v}")
        return v


# ── /todos ────────────────────────────────────────────────────

class Todo(BaseModel):
    userId:    int
    id:        int
    title:     str
    completed: bool

    @field_validator("completed")
    @classmethod
    def must_be_bool(cls, v) -> bool:
        if not isinstance(v, bool):
            raise ValueError(f"completed must be boolean, got {type(v)}")
        return v


# ── /albums ───────────────────────────────────────────────────

class Album(BaseModel):
    userId: int
    id:     int
    title:  str


# ── Validator functions ───────────────────────────────────────

def validate_list(model_class, records: list) -> tuple[int, list[str]]:
    """
    Validates a list of records against a Pydantic model.
    Returns (valid_count, list_of_error_strings).
    """
    errors = []
    valid  = 0

    for i, record in enumerate(records):
        try:
            model_class(**record)
            valid += 1
        except Exception as e:
            errors.append(f"Record {i} (id={record.get('id', '?')}): {e}")

    return valid, errors


def validate_single(model_class, record: dict) -> tuple[bool, str]:
    """Validates a single record. Returns (is_valid, error_message)."""
    try:
        model_class(**record)
        return True, ""
    except Exception as e:
        return False, str(e)
