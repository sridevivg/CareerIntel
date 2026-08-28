"""Users/Profile router."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.schemas.user import ProfileUpdateRequest, UserPublic

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", response_model=UserPublic, summary="Get current user profile")
def get_profile(current_user=Depends(get_current_user)):
    return UserPublic.model_validate(current_user)


@router.put("", response_model=UserPublic, summary="Update current user profile")
def update_profile(
    data: ProfileUpdateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    update_fields = data.model_dump(exclude_none=True)
    for field, value in update_fields.items():
        if hasattr(current_user, field):
            setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return UserPublic.model_validate(current_user)
