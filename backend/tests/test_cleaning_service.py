import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch
from app.core.cleaning_service import (
    DIRT_LEVEL_CONFIG, TASK_STATUS, generate_task_no,
    calculate_priority, calculate_deadline, get_housekeeper_workload,
    calculate_housekeeper_score, find_best_housekeeper,
    auto_assign_task, auto_create_cleaning_task, is_task_overdue,
    get_room_pending_task, can_room_be_available
)
from app.models.models import CleaningTask, User, Room, CheckIn, Reservation


class TestCleaningService(unittest.TestCase):

    def test_dirt_level_config(self):
        self.assertIn('light', DIRT_LEVEL_CONFIG)
        self.assertIn('medium', DIRT_LEVEL_CONFIG)
        self.assertIn('heavy', DIRT_LEVEL_CONFIG)
        self.assertEqual(DIRT_LEVEL_CONFIG['light']['weight'], 1)
        self.assertEqual(DIRT_LEVEL_CONFIG['medium']['minutes'], 60)
        self.assertEqual(DIRT_LEVEL_CONFIG['heavy']['base_priority'], 8)

    def test_task_status_constants(self):
        self.assertEqual(TASK_STATUS['PENDING'], 'pending')
        self.assertEqual(TASK_STATUS['ASSIGNED'], 'assigned')
        self.assertEqual(TASK_STATUS['IN_PROGRESS'], 'in_progress')
        self.assertEqual(TASK_STATUS['FOR_CHECK'], 'for_check')
        self.assertEqual(TASK_STATUS['COMPLETED'], 'completed')
        self.assertEqual(TASK_STATUS['REJECTED'], 'rejected')

    def test_generate_task_no(self):
        task_no = generate_task_no()
        self.assertTrue(task_no.startswith('CT'))
        self.assertEqual(len(task_no), 14)
        now = datetime.now()
        self.assertIn(now.strftime('%Y%m%d'), task_no)

    def test_calculate_priority_light(self):
        priority = calculate_priority('light')
        self.assertEqual(priority, 3)

    def test_calculate_priority_medium(self):
        priority = calculate_priority('medium')
        self.assertEqual(priority, 5)

    def test_calculate_priority_heavy(self):
        priority = calculate_priority('heavy')
        self.assertEqual(priority, 8)

    def test_calculate_priority_with_checkout_time(self):
        old_checkout = datetime.now() - timedelta(hours=5)
        priority = calculate_priority('medium', check_out_time=old_checkout)
        self.assertGreater(priority, 5)

    def test_calculate_priority_with_reservation(self):
        priority = calculate_priority('medium', has_reservation=True)
        self.assertEqual(priority, 8)

    def test_calculate_priority_max_10(self):
        priority = calculate_priority('heavy', check_out_time=datetime.now()-timedelta(hours=10), has_reservation=True)
        self.assertLessEqual(priority, 10)

    def test_calculate_deadline(self):
        now = datetime.now()
        deadline = calculate_deadline(now, 60, 5)
        self.assertGreater(deadline, now)
        expected_min = now + timedelta(minutes=60 + 30 + 3 * 60)
        self.assertAlmostEqual(deadline, expected_min, delta=timedelta(minutes=1))

    def test_calculate_deadline_high_priority(self):
        now = datetime.now()
        deadline_high = calculate_deadline(now, 60, 9)
        deadline_low = calculate_deadline(now, 60, 3)
        self.assertLess(deadline_high, deadline_low)

    def test_is_task_overdue_completed(self):
        task = MagicMock()
        task.status = TASK_STATUS['COMPLETED']
        task.deadline = datetime.now() - timedelta(hours=1)
        self.assertFalse(is_task_overdue(task))

    def test_is_task_overdue_no_deadline(self):
        task = MagicMock()
        task.status = TASK_STATUS['IN_PROGRESS']
        task.deadline = None
        self.assertFalse(is_task_overdue(task))

    def test_is_task_overdue_true(self):
        task = MagicMock()
        task.status = TASK_STATUS['IN_PROGRESS']
        task.deadline = datetime.now() - timedelta(hours=1)
        self.assertTrue(is_task_overdue(task))

    def test_is_task_overdue_false(self):
        task = MagicMock()
        task.status = TASK_STATUS['IN_PROGRESS']
        task.deadline = datetime.now() + timedelta(hours=1)
        self.assertFalse(is_task_overdue(task))

    def test_calculate_housekeeper_score_no_workload(self):
        db = MagicMock()
        mock_query = MagicMock()
        db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 0
        
        hk = User(id=1, username='cleaner1', role='housekeeper', is_active=True)
        task = MagicMock()
        task.dirt_level = 'medium'
        
        score = calculate_housekeeper_score(db, hk, task)
        self.assertEqual(score, 100.0)

    def test_calculate_housekeeper_score_with_workload(self):
        db = MagicMock()
        
        counts = [1, 0, 2]
        count_index = 0
        
        def create_mock_query(*args, **kwargs):
            mock_query = MagicMock()
            mock_query.filter.return_value = mock_query
            
            def mock_count():
                nonlocal count_index
                if count_index < len(counts):
                    result = counts[count_index]
                    count_index += 1
                    return result
                return 0
            
            mock_query.count.side_effect = mock_count
            return mock_query
        
        db.query.side_effect = create_mock_query
        
        hk = User(id=1, username='cleaner1', role='housekeeper', is_active=True)
        task = MagicMock()
        task.dirt_level = 'medium'
        
        score = calculate_housekeeper_score(db, hk, task)
        self.assertLess(score, 100.0)
        self.assertEqual(score, 86.0)

    def test_find_best_housekeeper(self):
        db = MagicMock()
        mock_query = MagicMock()
        db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        
        hk1 = User(id=1, username='cleaner1', real_name='保洁1', role='housekeeper', is_active=True)
        hk2 = User(id=2, username='cleaner2', real_name='保洁2', role='housekeeper', is_active=True)
        mock_query.all.return_value = [hk1, hk2]
        
        def count_side_effect():
            call_count = getattr(mock_query, '_call_count', 0)
            mock_query._call_count = call_count + 1
            if call_count % 3 == 0:
                return 0
            elif call_count % 3 == 1:
                return 0
            else:
                return 0
        
        mock_query.count.side_effect = count_side_effect
        
        task = MagicMock()
        task.dirt_level = 'medium'
        
        best = find_best_housekeeper(db, task)
        self.assertIsNotNone(best)
        self.assertIn(best, [hk1, hk2])

    def test_find_best_housekeeper_none(self):
        db = MagicMock()
        mock_query = MagicMock()
        db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = []
        
        task = MagicMock()
        best = find_best_housekeeper(db, task)
        self.assertIsNone(best)

    def test_can_room_be_available_true(self):
        db = MagicMock()
        mock_query = MagicMock()
        db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = None
        
        result = can_room_be_available(db, 1)
        self.assertTrue(result)

    def test_can_room_be_available_false(self):
        db = MagicMock()
        mock_query = MagicMock()
        db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = MagicMock()
        
        result = can_room_be_available(db, 1)
        self.assertFalse(result)

    @patch('app.core.cleaning_service.auto_assign_task')
    @patch('app.core.cleaning_service.datetime')
    def test_auto_create_cleaning_task_light_dirt(self, mock_datetime, mock_auto_assign):
        mock_now = datetime(2026, 6, 17, 12, 0, 0)
        mock_datetime.now.return_value = mock_now
        mock_datetime.combine = datetime.combine
        
        db = MagicMock()
        
        room = Room(id=1, room_no='101', room_type_id=1, status='cleaning')
        check_in = CheckIn(
            id=1, 
            room_id=1, 
            status='completed',
            check_in_time=mock_now - timedelta(days=1),
            check_out_time=mock_now
        )
        check_in.reservation = None
        
        mock_query = MagicMock()
        db.query.side_effect = lambda model: mock_query
        mock_query.filter.return_value = mock_query
        mock_query.first.side_effect = [room, None, None, None]
        
        mock_auto_assign.return_value = True
        
        result = auto_create_cleaning_task(db, check_in)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.dirt_level, 'light')
        self.assertEqual(result.status, TASK_STATUS['PENDING'])
        self.assertEqual(result.priority, 3)
        self.assertEqual(result.estimated_minutes, 45)
        db.add.assert_called_once()
        db.commit.assert_called()
        mock_auto_assign.assert_called_once()

    @patch('app.core.cleaning_service.datetime')
    def test_auto_assign_task_records_remark(self, mock_datetime):
        mock_now = datetime(2026, 6, 17, 12, 0, 0)
        mock_datetime.now.return_value = mock_now
        
        db = MagicMock()
        mock_query = MagicMock()
        db.query.side_effect = lambda model: mock_query
        mock_query.filter.return_value = mock_query
        
        def count_side_effect():
            return 0
        
        mock_query.count.side_effect = count_side_effect
        
        hk = User(id=1, username='cleaner1', real_name='保洁王阿姨', role='housekeeper', is_active=True)
        mock_query.all.return_value = [hk]
        
        task = CleaningTask(
            id=1, 
            task_no='CT202606170001', 
            room_id=1, 
            status=TASK_STATUS['PENDING'],
            dirt_level='medium',
            priority=5,
            estimated_minutes=60,
            created_at=mock_now
        )
        task.remark = '101房间退房清洁'
        
        result = auto_assign_task(db, task)
        
        self.assertTrue(result)
        self.assertEqual(task.status, TASK_STATUS['ASSIGNED'])
        self.assertEqual(task.housekeeper_id, 1)
        self.assertIn('自动分派给：保洁王阿姨', task.remark)
        self.assertIn('101房间退房清洁', task.remark)

    def test_auto_create_cleaning_task_existing_task(self):
        mock_now = datetime(2026, 6, 17, 12, 0, 0)
        
        db = MagicMock()
        
        room = Room(id=1, room_no='101', room_type_id=1, status='cleaning')
        check_in = CheckIn(id=1, room_id=1, status='completed')
        existing_task = CleaningTask(id=1, task_no='CT202606170001', room_id=1, status=TASK_STATUS['IN_PROGRESS'])
        
        mock_query = MagicMock()
        db.query.side_effect = lambda model: mock_query
        mock_query.filter.return_value = mock_query
        mock_query.first.side_effect = [room, existing_task]
        
        result = auto_create_cleaning_task(db, check_in)
        
        self.assertEqual(result, existing_task)
        db.add.assert_not_called()

    def test_get_room_pending_task(self):
        db = MagicMock()
        mock_query = MagicMock()
        db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        expected_task = MagicMock()
        mock_query.first.return_value = expected_task
        
        result = get_room_pending_task(db, 1)
        self.assertEqual(result, expected_task)


if __name__ == '__main__':
    unittest.main()
