"""Role-Based Access Control (RBAC) dependency factory."""
from typing import List

from fastapi import Depends, HTTPException, status

from app.models.user import User, RoleEnum
from app.middleware.auth import get_current_user


def require_roles(*allowed_roles: RoleEnum):
    """
    Return a FastAPI dependency that ensures the current user has one
    of the specified roles.

    Usage in a route::

        @router.get("/admin-only", dependencies=[Depends(require_roles(RoleEnum.ADMIN))])
        def admin_endpoint(): ...

    Or inject the user directly::

        @router.get("/data")
        def get_data(user: User = Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYST))):
            ...
    """

    def _role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role(s): {', '.join(r.value for r in allowed_roles)}. "
                       f"Your role: {current_user.role.value}.",
            )
        return current_user

    return _role_checker
