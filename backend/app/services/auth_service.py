from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    DuplicateEmailException,
    InactiveUserException,
    InvalidCredentialsException,
)
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository, user_repository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse


class AuthService:
    """Service encapsulating authentication and user registration business logic."""

    def __init__(self, user_repo: UserRepository = user_repository):
        self.user_repo = user_repo

    async def register_user(
        self, db: AsyncSession, register_data: RegisterRequest
    ) -> User:
        """Register a new user after verifying email uniqueness and hashing password."""
        normalized_email = register_data.email.strip().lower()
        existing_user = await self.user_repo.get_by_email(db, normalized_email)
        if existing_user:
            raise DuplicateEmailException("Email is already registered")

        hashed_pwd = hash_password(register_data.password)

        new_user = User(
            name=register_data.name,
            email=normalized_email,
            hashed_password=hashed_pwd,
            phone=register_data.phone,
            company_name=register_data.company_name,
            company_address=register_data.company_address,
            gst_number=register_data.gst_number,
            is_active=True,
        )

        created_user = await self.user_repo.create(db, new_user)
        return created_user

    async def authenticate_user(
        self, db: AsyncSession, login_data: LoginRequest
    ) -> TokenResponse:
        """Authenticate user credentials and issue JWT access token."""
        normalized_email = login_data.email.strip().lower()
        user = await self.user_repo.get_by_email(db, normalized_email)

        if not user:
            raise InvalidCredentialsException("Invalid credentials")

        if not verify_password(login_data.password, user.hashed_password):
            raise InvalidCredentialsException("Invalid credentials")

        if not user.is_active:
            raise InactiveUserException("User account is inactive")

        access_token = create_access_token(subject=str(user.id))
        return TokenResponse(access_token=access_token, token_type="bearer")


auth_service = AuthService()
