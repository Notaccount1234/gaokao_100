"""Admin router: list users, delete users."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, func, select

from app.core.deps import AdminDep, DbDep
from app.models.database import Essay, User
from app.schemas import AdminUserOut

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/users", response_model=list[AdminUserOut])
async def list_users(admin: AdminDep, db: DbDep) -> list[dict]:
    """List all users with their essay counts."""
    result = await db.execute(
        select(
            User.id,
            User.username,
            User.is_admin,
            User.created_at,
            func.count(Essay.id).label("essay_count"),
        )
        .outerjoin(Essay, Essay.user_id == User.id)
        .group_by(User.id)
        .order_by(User.created_at.desc())
    )
    rows = result.all()
    return [
        {
            "id": row.id,
            "username": row.username,
            "is_admin": row.is_admin,
            "created_at": row.created_at,
            "essay_count": row.essay_count,
        }
        for row in rows
    ]


@router.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
async def delete_user(user_id: int, admin: AdminDep, db: DbDep) -> dict:
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="不能删除当前登录的管理员账户")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    await db.delete(user)
    await db.commit()
    return {"detail": "用户已删除"}