from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from app.models.models import CleaningTask, User, Room, CheckIn, Reservation
import random
import string

DIRT_LEVEL_CONFIG = {
    'light': {'weight': 1, 'minutes': 45, 'base_priority': 3},
    'medium': {'weight': 2, 'minutes': 60, 'base_priority': 5},
    'heavy': {'weight': 3, 'minutes': 90, 'base_priority': 8}
}

TASK_STATUS = {
    'PENDING': 'pending',
    'ASSIGNED': 'assigned',
    'IN_PROGRESS': 'in_progress',
    'FOR_CHECK': 'for_check',
    'COMPLETED': 'completed',
    'REJECTED': 'rejected'
}

def generate_task_no() -> str:
    now = datetime.now()
    date_str = now.strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.digits, k=4))
    return f'CT{date_str}{random_str}'

def calculate_priority(dirt_level: str, check_out_time: Optional[datetime] = None, has_reservation: bool = False) -> int:
    config = DIRT_LEVEL_CONFIG.get(dirt_level, DIRT_LEVEL_CONFIG['medium'])
    priority = config['base_priority']
    
    if check_out_time:
        hours_since_checkout = (datetime.now() - check_out_time).total_seconds() / 3600
        if hours_since_checkout > 2:
            priority += 2
        if hours_since_checkout > 4:
            priority += 1
    
    if has_reservation:
        priority += 3
    
    return min(priority, 10)

def calculate_deadline(created_at: datetime, estimated_minutes: int, priority: int) -> datetime:
    urgency_hours = max(1, (10 - priority) // 2 + 1)
    buffer_minutes = estimated_minutes * 0.5
    total_minutes = estimated_minutes + buffer_minutes + urgency_hours * 60
    return created_at + timedelta(minutes=total_minutes)

def get_housekeeper_workload(db: Session, housekeeper_id: int) -> Dict[str, int]:
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())
    
    pending = db.query(CleaningTask).filter(
        CleaningTask.housekeeper_id == housekeeper_id,
        CleaningTask.status.in_([TASK_STATUS['PENDING'], TASK_STATUS['ASSIGNED']])
    ).count()
    
    in_progress = db.query(CleaningTask).filter(
        CleaningTask.housekeeper_id == housekeeper_id,
        CleaningTask.status == TASK_STATUS['IN_PROGRESS']
    ).count()
    
    total_today = db.query(CleaningTask).filter(
        CleaningTask.housekeeper_id == housekeeper_id,
        CleaningTask.created_at >= today_start,
        CleaningTask.created_at <= today_end
    ).count()
    
    return {
        'pending_count': pending,
        'in_progress_count': in_progress,
        'total_today': total_today
    }

def calculate_housekeeper_score(db: Session, housekeeper: User, task: CleaningTask) -> float:
    workload = get_housekeeper_workload(db, housekeeper.id)
    
    score = 100.0
    
    score -= workload['pending_count'] * 10
    score -= workload['in_progress_count'] * 15
    score -= workload['total_today'] * 2
    
    if workload['in_progress_count'] > 0:
        score -= 20
    
    if workload['pending_count'] > 3:
        score -= 30
    
    task_weight = DIRT_LEVEL_CONFIG.get(task.dirt_level, DIRT_LEVEL_CONFIG['medium'])['weight']
    current_weight = workload['pending_count'] * 2 + workload['in_progress_count'] * 3
    if current_weight + task_weight > 8:
        score -= 40
    
    return max(score, 0)

def find_best_housekeeper(db: Session, task: CleaningTask) -> Optional[User]:
    housekeepers = db.query(User).filter(
        User.role == 'housekeeper',
        User.is_active == True
    ).all()
    
    if not housekeepers:
        return None
    
    scored = []
    for hk in housekeepers:
        score = calculate_housekeeper_score(db, hk, task)
        if score > 0:
            scored.append((hk, score))
    
    if not scored:
        return housekeepers[0]
    
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[0][0]

def auto_assign_task(db: Session, task: CleaningTask) -> bool:
    housekeeper = find_best_housekeeper(db, task)
    if not housekeeper:
        return False
    
    task.housekeeper_id = housekeeper.id
    task.status = TASK_STATUS['ASSIGNED']
    task.assigned_at = datetime.now()
    
    if not task.deadline:
        task.deadline = calculate_deadline(task.created_at, task.estimated_minutes, task.priority)
    
    assign_note = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 系统自动分派给：{housekeeper.real_name or housekeeper.username}"
    if task.remark:
        task.remark = task.remark + "\n" + assign_note
    else:
        task.remark = assign_note
    
    db.commit()
    return True

def auto_create_cleaning_task(db: Session, check_in: CheckIn) -> Optional[CleaningTask]:
    room = db.query(Room).filter(Room.id == check_in.room_id).first()
    if not room:
        return None
    
    existing_task = db.query(CleaningTask).filter(
        CleaningTask.room_id == room.id,
        CleaningTask.status.notin_([TASK_STATUS['COMPLETED']])
    ).first()
    
    if existing_task:
        return existing_task
    
    nights = 1
    if check_in.reservation:
        nights = check_in.reservation.nights
    elif check_in.check_out_time and check_in.check_in_time:
        nights = max(1, (check_in.check_out_time - check_in.check_in_time).days)
    
    if nights == 1:
        dirt_level = 'light'
    elif nights <= 3:
        dirt_level = 'medium'
    else:
        dirt_level = 'heavy'
    
    today = datetime.now().date()
    has_reservation = db.query(Reservation).filter(
        Reservation.room_id == room.id,
        Reservation.check_in_date <= today + timedelta(days=1),
        Reservation.status.in_(['pending', 'confirmed'])
    ).first() is not None
    
    priority = calculate_priority(dirt_level, check_in.check_out_time, has_reservation)
    config = DIRT_LEVEL_CONFIG.get(dirt_level, DIRT_LEVEL_CONFIG['medium'])
    estimated_minutes = config['minutes']
    
    now = datetime.now()
    task = CleaningTask(
        task_no=generate_task_no(),
        room_id=room.id,
        check_in_id=check_in.id,
        dirt_level=dirt_level,
        status=TASK_STATUS['PENDING'],
        priority=priority,
        estimated_minutes=estimated_minutes,
        remark=f'{room.room_no}房间退房清洁，入住{nights}晚',
        created_at=now
    )
    
    task.deadline = calculate_deadline(now, estimated_minutes, priority)
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    auto_assign_task(db, task)
    
    return task

def is_task_overdue(task: CleaningTask) -> bool:
    if task.status in [TASK_STATUS['COMPLETED']]:
        return False
    if not task.deadline:
        return False
    return datetime.now() > task.deadline

def get_room_pending_task(db: Session, room_id: int) -> Optional[CleaningTask]:
    return db.query(CleaningTask).filter(
        CleaningTask.room_id == room_id,
        CleaningTask.status.notin_([TASK_STATUS['COMPLETED']])
    ).first()

def can_room_be_available(db: Session, room_id: int) -> bool:
    pending_task = get_room_pending_task(db, room_id)
    return pending_task is None
