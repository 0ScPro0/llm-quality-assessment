"""Auth endpoints."""

from fastapi import APIRouter, status

from api.deps import CurrentUser, DbSession
from schemas.auth_schemas import AuthResponse, LoginRequest, RegisterRequest, Token, UserRead
from services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, session: DbSession) -> AuthResponse:
    user = await auth_service.register_user(
        session,
        name=payload.name,
        email=payload.email,
        password=payload.password,
        role=payload.role,
    )
    token = Token(**auth_service.issue_tokens(user))
    return AuthResponse(user=UserRead.model_validate(user), token=token)


@router.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest, session: DbSession) -> AuthResponse:
    user = await auth_service.authenticate_user(session, email=payload.email, password=payload.password)
    token = Token(**auth_service.issue_tokens(user))
    return AuthResponse(user=UserRead.model_validate(user), token=token)


@router.get("/me", response_model=UserRead)
async def me(current_user: CurrentUser) -> UserRead:
    return UserRead.model_validate(current_user)
