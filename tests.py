import sqlite3
import tempfile
import unittest
from pathlib import Path

import app


class AttendanceSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_attendance.db"
        self.conn = app.connect(self.db_path)
        app.init_db(self.conn)
        app.seed_sample_data(self.conn)

    def tearDown(self):
        self.conn.close()
        self.temp_dir.cleanup()

    def scalar(self, sql):
        return self.conn.execute(sql).fetchone()[0]

    def test_seed_counts(self):
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM students"), 3)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM courses"), 2)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM enrollments"), 6)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM attendance"), 9)

    def test_attendance_percentage_query(self):
        row = self.conn.execute(
            """
            SELECT ROUND(
                100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.attendance_id),
                2
            ) AS percentage
            FROM enrollments e
            INNER JOIN students s ON s.student_id = e.student_id
            INNER JOIN courses c ON c.course_id = e.course_id
            LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
            WHERE s.roll_no = 'S002' AND c.course_code = 'PY101'
            GROUP BY e.enrollment_id
            """
        ).fetchone()
        self.assertEqual(row["percentage"], 0.0)

    def test_daily_summary_query(self):
        rows = self.conn.execute(
            """
            SELECT c.course_code,
                   COUNT(a.attendance_id) AS marked,
                   SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present,
                   SUM(CASE WHEN a.status = 'A' THEN 1 ELSE 0 END) AS absent
            FROM attendance a
            INNER JOIN enrollments e ON e.enrollment_id = a.enrollment_id
            INNER JOIN courses c ON c.course_id = e.course_id
            WHERE a.attendance_date = '2026-06-01'
            GROUP BY c.course_id
            ORDER BY c.course_code
            """
        ).fetchall()
        self.assertEqual([dict(row) for row in rows], [
            {"course_code": "DB201", "marked": 3, "present": 2, "absent": 1},
            {"course_code": "PY101", "marked": 3, "present": 2, "absent": 1},
        ])

    def test_duplicate_seed_does_not_duplicate_data(self):
        app.seed_sample_data(self.conn)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM students"), 3)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM attendance"), 9)


if __name__ == "__main__":
    unittest.main()
