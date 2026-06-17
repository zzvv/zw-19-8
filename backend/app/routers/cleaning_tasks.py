from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import CleaningTask, User, Room, CheckIn
from app.schemas.schemas import (
    CleaningTaskOut, CleaningTaskCreate, CleaningTaskAssign,
    CleaningTaskStart, CleaningTaskComplete, CleaningTaskAccept,
    HousekeeperOut, HousekeeperWorkload
)
from app.routers.auth import get_current_user, require_role
from app.core.cleaning_service import (
    TASK_STATUS, generate_task_no, auto_assign_task,
    is_task_overdue, get_housekeeper_workload, find_best_housekeeper,
    calculate_deadline, auto_create_cleaning_task
)

router = APIRouter()

def enrich_task_with_overdue(task: CleaningTask) -> CleaningTask:
    task.is_overdue = is_task_overdue(task)
    return task

@router.get("", response_model=List[CleaningTaskOut])
def list_tasks(
    status: Optional[str] = None,
    housekeeper_id: Optional[int] = None,
    room_id: Optional[int] = None,
    dirt_level: Optional[str] = None,
    only_overdue: bool = False,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    q = db.query(CleaningTask)
    
    if status:
        q = q.filter(CleaningTask.status == status)
    if housekeeper_id:
        q = q.filter(CleaningTask.housekeeper_id == housekeeper_id)
    if room_id:
        q = q.filter(CleaningTask.room_id == room_id)
    if dirt_level:
        q = q.filter(CleaningTask.dirt_level == dirt_level)
    
    if current_user.role == 'housekeeper':
        q = q.filter(CleaningTask.housekeeper_id == current_user.id)
    
    tasks = q.order_by(CleaningTask.priority.desc(), CleaningTask.created_at.desc()).all()
    
    if only_overdue:
        tasks = [t for t in tasks if is_task_overdue(t)]
    
    return [enrich_task_with_overdue(t) for t in tasks]

@router.get("/housekeepers", response_model=List[HousekeeperOut])
def list_housekeepers(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    housekeepers = db.query(User).filter(
        User.role == 'housekeeper',
        User.is_active == True
    ).order_by(User.real_name, User.username).all()
    return housekeepers

@router.get("/housekeepers/workload", response_model=List[HousekeeperWorkload])
def get_housekeepers_workload(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    housekeepers = db.query(User).filter(
        User.role == 'housekeeper',
        User.is_active == True
    ).order_by(User.real_name, User.username).all()
    
    result = []
    for hk in housekeepers:
        workload = get_housekeeper_workload(db, hk.id)
        result.append(HousekeeperWorkload(
            housekeeper=HousekeeperOut.from_orm(hk),
            **workload
        ))
    
    return result

@router.post("", response_model=CleaningTaskOut)
def create_task(
    data: CleaningTaskCreate,
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager", "receptionist")
):
    room = db.query(Room).filter(Room.id == data.room_id).first()
    if not room:
        raise HTTPException(status_code=400, detail="房间不存在")
    
    existing_task = db.query(CleaningTask).filter(
        CleaningTask.room_id == data.room_id,
        CleaningTask.status.notin_([TASK_STATUS['COMPLETED']])
    ).first()
    
    if existing_task:
        raise HTTPException(status_code=400, detail="该房间已有未完成的保洁任务")
    
    task = CleaningTask(
        task_no=generate_task_no(),
        **data.dict()
    )
    
    if not task.deadline:
        task.deadline = calculate_deadline(task.created_at, task.estimated_minutes, task.priority)
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return enrich_task_with_overdue(task)

@router.post("/auto-create-from-checkout/{cid}", response_model=CleaningTaskOut)
def auto_create_from_checkout(
    cid: int,
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager", "receptionist")
):
    check_in = db.query(CheckIn).filter(CheckIn.id == cid).first()
    if not check_in:
        raise HTTPException(status_code=404, detail="入住单不存在")
    
    if check_in.status != 'completed':
        raise HTTPException(status_code=400, detail="入住单未退房")
    
    task = auto_create_cleaning_task(db, check_in)
    if not task:
        raise HTTPException(status_code=500, detail="创建保洁任务失败")
    
    return enrich_task_with_overdue(task)

@router.post("/batch-auto-assign")
def batch_auto_assign(
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager", "receptionist")
):
    pending_tasks = db.query(CleaningTask).filter(
        CleaningTask.status == TASK_STATUS['PENDING']
    ).order_by(CleaningTask.priority.desc(), CleaningTask.created_at.asc()).all()
    
    success_count = 0
    failed_count = 0
    
    for task in pending_tasks:
        if auto_assign_task(db, task):
            success_count += 1
        else:
            failed_count += 1
    
    return {
        "message": "批量分派完成",
        "success_count": success_count,
        "failed_count": failed_count
    }

@router.get("/{tid}", response_model=CleaningTaskOut)
def get_task(tid: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if current_user.role == 'housekeeper' and task.housekeeper_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权查看此任务")
    
    return enrich_task_with_overdue(task)

@router.post("/{tid}/assign", response_model=CleaningTaskOut)
def assign_task(
    tid: int,
    data: CleaningTaskAssign,
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager", "receptionist")
):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status == TASK_STATUS['COMPLETED']:
        raise HTTPException(status_code=400, detail="任务已完成，无法分派")
    
    housekeeper = db.query(User).filter(
        User.id == data.housekeeper_id,
        User.role == 'housekeeper',
        User.is_active == True
    ).first()
    
    if not housekeeper:
        raise HTTPException(status_code=400, detail="保洁员不存在或无效")
    
    task.housekeeper_id = data.housekeeper_id
    task.status = TASK_STATUS['ASSIGNED']
    task.assigned_at = datetime.now()
    
    if data.deadline:
        task.deadline = data.deadline
    elif not task.deadline:
        task.deadline = calculate_deadline(task.created_at, task.estimated_minutes, task.priority)
    
    assign_note = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 分派给：{housekeeper.real_name or housekeeper.username}"
    if hasattr(data, 'remark') and data.remark:
        assign_note += f"，备注：{data.remark}"
    
    if task.remark:
        task.remark = task.remark + "\n" + assign_note
    else:
        task.remark = assign_note
    
    db.commit()
    db.refresh(task)
    
    return enrich_task_with_overdue(task)

@router.post("/{tid}/auto-assign", response_model=CleaningTaskOut)
def auto_assign(
    tid: int,
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager", "receptionist")
):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status == TASK_STATUS['COMPLETED']:
        raise HTTPException(status_code=400, detail="任务已完成，无法分派")
    
    if not auto_assign_task(db, task):
        raise HTTPException(status_code=500, detail="自动分派失败，无可用保洁员")
    
    db.refresh(task)
    return enrich_task_with_overdue(task)

@router.post("/{tid}/start", response_model=CleaningTaskOut)
def start_task(
    tid: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if current_user.role == 'housekeeper' and task.housekeeper_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作此任务")
    
    if task.status not in [TASK_STATUS['ASSIGNED'], TASK_STATUS['REJECTED']]:
        raise HTTPException(status_code=400, detail="任务状态不允许开始")
    
    task.status = TASK_STATUS['IN_PROGRESS']
    task.started_at = datetime.now()
    
    db.commit()
    db.refresh(task)
    
    return enrich_task_with_overdue(task)

@router.post("/{tid}/complete", response_model=CleaningTaskOut)
def complete_task(
    tid: int,
    data: CleaningTaskComplete,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if current_user.role == 'housekeeper' and task.housekeeper_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作此任务")
    
    if task.status != TASK_STATUS['IN_PROGRESS']:
        raise HTTPException(status_code=400, detail="任务未在进行中")
    
    task.status = TASK_STATUS['FOR_CHECK']
    task.completed_at = datetime.now()
    
    if data.remark:
        task.remark = data.remark
    
    db.commit()
    db.refresh(task)
    
    return enrich_task_with_overdue(task)

@router.post("/{tid}/accept", response_model=CleaningTaskOut)
def accept_task(
    tid: int,
    data: CleaningTaskAccept,
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager", "receptionist")
):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status != TASK_STATUS['FOR_CHECK']:
        raise HTTPException(status_code=400, detail="任务未在待验收状态")
    
    if data.accept_result == 'pass':
        task.status = TASK_STATUS['COMPLETED']
        task.accept_result = 'pass'
        task.accepted_at = datetime.now()
        
        if task.room:
            task.room.status = 'available'
    
    elif data.accept_result == 'reject':
        task.status = TASK_STATUS['REJECTED']
        task.accept_result = 'reject'
        task.accepted_at = datetime.now()
        task.reject_reason = data.reject_reason
        task.priority = min(task.priority + 2, 10)
        
        task.deadline = calculate_deadline(datetime.now(), task.estimated_minutes, task.priority)
        
        reject_note = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 验收打回，原因：{data.reject_reason or '未填写'}"
        if task.remark:
            task.remark = task.remark + "\n" + reject_note
        else:
            task.remark = reject_note
    
    else:
        raise HTTPException(status_code=400, detail="无效的验收结果")
    
    db.commit()
    db.refresh(task)
    
    return enrich_task_with_overdue(task)

@router.post("/{tid}/reassign", response_model=CleaningTaskOut)
def reassign_task(
    tid: int,
    data: CleaningTaskAssign,
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager", "receptionist")
):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status == TASK_STATUS['COMPLETED']:
        raise HTTPException(status_code=400, detail="任务已完成，无法重新分派")
    
    housekeeper = db.query(User).filter(
        User.id == data.housekeeper_id,
        User.role == 'housekeeper',
        User.is_active == True
    ).first()
    
    if not housekeeper:
        raise HTTPException(status_code=400, detail="保洁员不存在或无效")
    
    old_housekeeper_name = ''
    if task.housekeeper:
        old_housekeeper_name = task.housekeeper.real_name or task.housekeeper.username
    new_housekeeper_name = housekeeper.real_name or housekeeper.username
    
    task.housekeeper_id = data.housekeeper_id
    task.status = TASK_STATUS['ASSIGNED']
    task.assigned_at = datetime.now()
    task.started_at = None
    task.completed_at = None
    task.accepted_at = None
    task.accept_result = None
    task.reject_reason = None
    
    if data.deadline:
        task.deadline = data.deadline
    elif not task.deadline:
        task.deadline = calculate_deadline(datetime.now(), task.estimated_minutes, task.priority)
    
    reassign_note = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 改派：{old_housekeeper_name or '无'} → {new_housekeeper_name}"
    if hasattr(data, 'remark') and data.remark:
        reassign_note += f"，原因：{data.remark}"
    
    if task.remark:
        task.remark = task.remark + "\n" + reassign_note
    else:
        task.remark = reassign_note
    
    db.commit()
    db.refresh(task)
    
    return enrich_task_with_overdue(task)

@router.delete("/{tid}")
def delete_task(
    tid: int,
    db: Session = Depends(get_db),
    _ = require_role("admin", "manager")
):
    task = db.query(CleaningTask).filter(CleaningTask.id == tid).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    db.delete(task)
    db.commit()
    
    return {"message": "任务已删除"}
