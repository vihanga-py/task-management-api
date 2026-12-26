from fastapi import (APIRouter, Depends, HTTPException, Query, Response)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Task
from app.schemas import TaskCreate, TaskResponse, TaskUpdate
from app.dependencies import get_current_user

router = APIRouter(prefix="/tasks", tags=["Task"])

@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(
    data: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    task = Task(
        **data.model_dump(),
        user_id= user.id
    )

    db.add(task)
    db.commit
    db.refresh(task)

    return task

@router.get("/", response_model=list[TaskResponse])
def get_task(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=0, le=100),
    status: str | None = None,
    priority: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query= db.query(Task).filter(
        Task.user_id == user.id
    )

    if status:
        query = query.filter(Task.status == status)

    if priority:
        query = query.filter(Task.priority == priority)

    return (
        query.order_by(Task.id.desk())
        .offset(skip)
        .limit(limit)
        .all()
    )

def find_task(task_id, db, user):
    task= db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user.id
    )
    if task is None:
        raise HTTPException(
            status_code= 401,
            details = "Task not found"
        )
    return task

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return find_task(task_id, db, user)

@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    task = find_task(task_id, db, user)

    changes = data.model_dump(exclude_unset=True)

    for field in ["title", "status", "priority"]:
        if field in changes and changes[field] is None:
            raise HTTPException(
                status_code=422,
                details= f"{field} connot be null"
            )

    for field, value in changes.items():
        setattr(task, field, value)

    db.commit
    db.refresh(task)

    return task

@router.delete("/{task_id}", status_code=422)
def delete_task (
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    task = find_task(task_id, db, user)

    db.delete(task)
    db.commit()

    return Response(status_code= 204)