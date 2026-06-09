# Student Attendance Management System

A menu-driven Python and SQLite app for schools, colleges, and training institutes to manage students, courses, enrollments, attendance, and reports.

## Features

- Student registration, listing, updating, and deletion
- Course creation, listing, updating, and deletion
- Student enrollment in courses
- Daily attendance marking with `P` for present and `A` for absent
- Attendance history by student
- Attendance percentage calculation by enrollment
- Students below attendance threshold, defaulting to 75%
- Course-wise attendance reports
- Daily attendance summaries
- Absent student reports
- Monthly attendance summaries

## Requirements

- Python 3.8 or newer
- No external packages required

## Project Files

- `app.py` - complete menu-driven Python application
- `schema.sql` - SQLite table definitions
- `tests.py` - smoke tests for schema, seed data, and report queries
- `requirements.txt` - notes that only the Python standard library is used
- `run_app.bat` - Windows launcher
- `demo_inputs.txt` - sample menu choices for a quick demo

## Run

```bash
python app.py
```

The app creates `attendance.db` in the same folder.

On Windows, you can also double-click `run_app.bat` or run:

```bat
run_app.bat
```

To initialize the database and add sample data:

```bash
python app.py --seed
```

To create or seed a custom database:

```bash
python app.py --db demo_attendance.db --seed
```

To initialize the database without opening the menu:

```bash
python app.py --no-menu
```

## Test

```bash
python tests.py
```

The tests create a temporary database, seed sample data, and verify attendance report calculations.

## Tables

### `students`

Stores student profile data.

- `student_id`
- `roll_no`
- `name`
- `email`
- `phone`
- `created_at`

### `courses`

Stores course information.

- `course_id`
- `course_code`
- `course_name`
- `trainer`
- `created_at`

### `enrollments`

Connects students to courses.

- `enrollment_id`
- `student_id`
- `course_id`
- `enrolled_on`

### `attendance`

Stores daily attendance for each enrollment.

- `attendance_id`
- `enrollment_id`
- `attendance_date`
- `status`
- `remarks`
- `marked_at`

## SQL Concepts Used

- `INSERT`, `UPDATE`, `DELETE`, `SELECT`
- `INNER JOIN` for student, course, and attendance relationships
- `LEFT JOIN` for reports that include records even when attendance has not been marked
- `COUNT()` and `SUM()` for totals
- `GROUP BY` for course-wise, monthly, and percentage reports
- Aggregate calculations for attendance percentages

## Suggested Demo Flow

1. Run `python app.py --seed`.
2. Choose `2` to list students.
3. Choose `6` to list courses.
4. Choose `10` to list enrollments.
5. Choose `13` to calculate attendance percentage for an enrollment.
6. Choose `14`, then `1`, to view students below 75%.
7. Choose `14`, then `3`, and enter `2026-06-01` for a daily summary.
