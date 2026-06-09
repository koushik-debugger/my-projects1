import argparse
import sqlite3
from datetime import date, datetime
from pathlib import Path


DB_FILE = "attendance.db"
PRESENT_VALUES = {"P", "A"}


def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            phone TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code TEXT NOT NULL UNIQUE,
            course_name TEXT NOT NULL,
            trainer TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS enrollments (
            enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enrolled_on TEXT NOT NULL DEFAULT CURRENT_DATE,
            UNIQUE(student_id, course_id),
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            enrollment_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('P', 'A')),
            remarks TEXT,
            marked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(enrollment_id, attendance_date),
            FOREIGN KEY (enrollment_id) REFERENCES enrollments(enrollment_id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()


def input_required(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Value is required.")


def input_optional(prompt):
    value = input(prompt).strip()
    return value or None


def input_int(prompt):
    while True:
        try:
            return int(input_required(prompt))
        except ValueError:
            print("Please enter a valid number.")


def input_date(prompt, default_today=False):
    while True:
        raw = input(prompt).strip()
        if not raw and default_today:
            return date.today().isoformat()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Use YYYY-MM-DD format.")


def print_rows(rows, columns, empty_message="No records found."):
    rows = list(rows)
    if not rows:
        print(empty_message)
        return

    widths = []
    for col in columns:
        widths.append(max(len(col), *(len(str(row[col] if row[col] is not None else "")) for row in rows)))

    header = " | ".join(col.ljust(widths[i]) for i, col in enumerate(columns))
    print(header)
    print("-" * len(header))
    for row in rows:
        print(" | ".join(str(row[col] if row[col] is not None else "").ljust(widths[i]) for i, col in enumerate(columns)))


def register_student(conn):
    print("\nRegister Student")
    roll_no = input_required("Roll number: ")
    name = input_required("Name: ")
    email = input_optional("Email: ")
    phone = input_optional("Phone: ")
    try:
        conn.execute(
            "INSERT INTO students (roll_no, name, email, phone) VALUES (?, ?, ?, ?)",
            (roll_no, name, email, phone),
        )
        conn.commit()
        print("Student registered.")
    except sqlite3.IntegrityError as exc:
        print(f"Could not register student: {exc}")


def update_student(conn):
    print("\nUpdate Student")
    student_id = input_int("Student ID: ")
    row = conn.execute("SELECT * FROM students WHERE student_id = ?", (student_id,)).fetchone()
    if not row:
        print("Student not found.")
        return

    print("Press Enter to keep the current value.")
    roll_no = input(f"Roll number [{row['roll_no']}]: ").strip() or row["roll_no"]
    name = input(f"Name [{row['name']}]: ").strip() or row["name"]
    email = input(f"Email [{row['email'] or ''}]: ").strip() or row["email"]
    phone = input(f"Phone [{row['phone'] or ''}]: ").strip() or row["phone"]
    try:
        conn.execute(
            "UPDATE students SET roll_no = ?, name = ?, email = ?, phone = ? WHERE student_id = ?",
            (roll_no, name, email, phone, student_id),
        )
        conn.commit()
        print("Student updated.")
    except sqlite3.IntegrityError as exc:
        print(f"Could not update student: {exc}")


def delete_student(conn):
    student_id = input_int("\nStudent ID to delete: ")
    deleted = conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,)).rowcount
    conn.commit()
    print("Student deleted." if deleted else "Student not found.")


def list_students(conn):
    rows = conn.execute(
        """
        SELECT student_id, roll_no, name, COALESCE(email, '') AS email, COALESCE(phone, '') AS phone
        FROM students
        ORDER BY name
        """
    )
    print_rows(rows, ["student_id", "roll_no", "name", "email", "phone"])


def create_course(conn):
    print("\nCreate Course")
    course_code = input_required("Course code: ")
    course_name = input_required("Course name: ")
    trainer = input_optional("Trainer/teacher: ")
    try:
        conn.execute(
            "INSERT INTO courses (course_code, course_name, trainer) VALUES (?, ?, ?)",
            (course_code, course_name, trainer),
        )
        conn.commit()
        print("Course created.")
    except sqlite3.IntegrityError as exc:
        print(f"Could not create course: {exc}")


def update_course(conn):
    print("\nUpdate Course")
    course_id = input_int("Course ID: ")
    row = conn.execute("SELECT * FROM courses WHERE course_id = ?", (course_id,)).fetchone()
    if not row:
        print("Course not found.")
        return

    print("Press Enter to keep the current value.")
    code = input(f"Course code [{row['course_code']}]: ").strip() or row["course_code"]
    name = input(f"Course name [{row['course_name']}]: ").strip() or row["course_name"]
    trainer = input(f"Trainer [{row['trainer'] or ''}]: ").strip() or row["trainer"]
    try:
        conn.execute(
            "UPDATE courses SET course_code = ?, course_name = ?, trainer = ? WHERE course_id = ?",
            (code, name, trainer, course_id),
        )
        conn.commit()
        print("Course updated.")
    except sqlite3.IntegrityError as exc:
        print(f"Could not update course: {exc}")


def delete_course(conn):
    course_id = input_int("\nCourse ID to delete: ")
    deleted = conn.execute("DELETE FROM courses WHERE course_id = ?", (course_id,)).rowcount
    conn.commit()
    print("Course deleted." if deleted else "Course not found.")


def list_courses(conn):
    rows = conn.execute(
        """
        SELECT course_id, course_code, course_name, COALESCE(trainer, '') AS trainer
        FROM courses
        ORDER BY course_name
        """
    )
    print_rows(rows, ["course_id", "course_code", "course_name", "trainer"])


def enroll_student(conn):
    print("\nEnroll Student")
    list_students(conn)
    student_id = input_int("Student ID: ")
    list_courses(conn)
    course_id = input_int("Course ID: ")
    enrolled_on = input_date("Enrollment date (YYYY-MM-DD, blank for today): ", default_today=True)
    try:
        conn.execute(
            "INSERT INTO enrollments (student_id, course_id, enrolled_on) VALUES (?, ?, ?)",
            (student_id, course_id, enrolled_on),
        )
        conn.commit()
        print("Student enrolled.")
    except sqlite3.IntegrityError as exc:
        print(f"Could not enroll student: {exc}")


def list_enrollments(conn):
    rows = conn.execute(
        """
        SELECT e.enrollment_id, s.roll_no, s.name, c.course_code, c.course_name, e.enrolled_on
        FROM enrollments e
        INNER JOIN students s ON s.student_id = e.student_id
        INNER JOIN courses c ON c.course_id = e.course_id
        ORDER BY c.course_name, s.name
        """
    )
    print_rows(rows, ["enrollment_id", "roll_no", "name", "course_code", "course_name", "enrolled_on"])


def mark_attendance(conn):
    print("\nMark Daily Attendance")
    list_courses(conn)
    course_id = input_int("Course ID: ")
    attendance_date = input_date("Attendance date (YYYY-MM-DD, blank for today): ", default_today=True)
    rows = conn.execute(
        """
        SELECT e.enrollment_id, s.roll_no, s.name
        FROM enrollments e
        INNER JOIN students s ON s.student_id = e.student_id
        WHERE e.course_id = ?
        ORDER BY s.name
        """,
        (course_id,),
    ).fetchall()
    if not rows:
        print("No enrolled students for this course.")
        return

    for row in rows:
        while True:
            status = input(f"{row['roll_no']} - {row['name']} (P/A, blank=P): ").strip().upper() or "P"
            if status in PRESENT_VALUES:
                break
            print("Enter P for present or A for absent.")
        remarks = input("Remarks (optional): ").strip() or None
        conn.execute(
            """
            INSERT INTO attendance (enrollment_id, attendance_date, status, remarks)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(enrollment_id, attendance_date)
            DO UPDATE SET status = excluded.status, remarks = excluded.remarks, marked_at = CURRENT_TIMESTAMP
            """,
            (row["enrollment_id"], attendance_date, status, remarks),
        )
    conn.commit()
    print("Attendance saved.")


def attendance_history(conn):
    print("\nAttendance History")
    list_students(conn)
    student_id = input_int("Student ID: ")
    rows = conn.execute(
        """
        SELECT a.attendance_date, c.course_code, c.course_name, a.status, COALESCE(a.remarks, '') AS remarks
        FROM attendance a
        INNER JOIN enrollments e ON e.enrollment_id = a.enrollment_id
        INNER JOIN courses c ON c.course_id = e.course_id
        WHERE e.student_id = ?
        ORDER BY a.attendance_date DESC, c.course_code
        """,
        (student_id,),
    )
    print_rows(rows, ["attendance_date", "course_code", "course_name", "status", "remarks"])


def attendance_percentage(conn):
    print("\nAttendance Percentage")
    list_enrollments(conn)
    enrollment_id = input_int("Enrollment ID: ")
    row = conn.execute(
        """
        SELECT s.roll_no, s.name, c.course_code, c.course_name,
               COUNT(a.attendance_id) AS total_classes,
               SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present_classes,
               ROUND(
                   CASE
                       WHEN COUNT(a.attendance_id) = 0 THEN 0
                       ELSE 100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.attendance_id)
                   END,
                   2
               ) AS percentage
        FROM enrollments e
        INNER JOIN students s ON s.student_id = e.student_id
        INNER JOIN courses c ON c.course_id = e.course_id
        LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
        WHERE e.enrollment_id = ?
        GROUP BY e.enrollment_id
        """,
        (enrollment_id,),
    ).fetchone()
    if not row:
        print("Enrollment not found.")
        return
    print_rows([row], ["roll_no", "name", "course_code", "course_name", "total_classes", "present_classes", "percentage"])


def report_below_threshold(conn):
    threshold = float(input("Threshold percentage (blank for 75): ").strip() or "75")
    rows = conn.execute(
        """
        SELECT s.roll_no, s.name, c.course_code, c.course_name,
               COUNT(a.attendance_id) AS total_classes,
               SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present_classes,
               ROUND(
                   CASE
                       WHEN COUNT(a.attendance_id) = 0 THEN 0
                       ELSE 100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.attendance_id)
                   END,
                   2
               ) AS percentage
        FROM enrollments e
        INNER JOIN students s ON s.student_id = e.student_id
        INNER JOIN courses c ON c.course_id = e.course_id
        LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
        GROUP BY e.enrollment_id
        HAVING percentage < ?
        ORDER BY percentage, s.name
        """,
        (threshold,),
    )
    print_rows(rows, ["roll_no", "name", "course_code", "course_name", "total_classes", "present_classes", "percentage"])


def report_course_wise(conn):
    list_courses(conn)
    course_id = input_int("Course ID: ")
    rows = conn.execute(
        """
        SELECT s.roll_no, s.name,
               COUNT(a.attendance_id) AS total_classes,
               SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present_classes,
               SUM(CASE WHEN a.status = 'A' THEN 1 ELSE 0 END) AS absent_classes,
               ROUND(
                   CASE
                       WHEN COUNT(a.attendance_id) = 0 THEN 0
                       ELSE 100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.attendance_id)
                   END,
                   2
               ) AS percentage
        FROM enrollments e
        INNER JOIN students s ON s.student_id = e.student_id
        LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
        WHERE e.course_id = ?
        GROUP BY e.enrollment_id
        ORDER BY s.name
        """,
        (course_id,),
    )
    print_rows(rows, ["roll_no", "name", "total_classes", "present_classes", "absent_classes", "percentage"])


def report_daily_summary(conn):
    attendance_date = input_date("Attendance date (YYYY-MM-DD, blank for today): ", default_today=True)
    rows = conn.execute(
        """
        SELECT c.course_code, c.course_name,
               COUNT(a.attendance_id) AS marked,
               SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present,
               SUM(CASE WHEN a.status = 'A' THEN 1 ELSE 0 END) AS absent
        FROM attendance a
        INNER JOIN enrollments e ON e.enrollment_id = a.enrollment_id
        INNER JOIN courses c ON c.course_id = e.course_id
        WHERE a.attendance_date = ?
        GROUP BY c.course_id
        ORDER BY c.course_code
        """,
        (attendance_date,),
    )
    print_rows(rows, ["course_code", "course_name", "marked", "present", "absent"])


def report_absent_students(conn):
    attendance_date = input_date("Attendance date (YYYY-MM-DD, blank for today): ", default_today=True)
    rows = conn.execute(
        """
        SELECT s.roll_no, s.name, c.course_code, c.course_name, COALESCE(a.remarks, '') AS remarks
        FROM attendance a
        INNER JOIN enrollments e ON e.enrollment_id = a.enrollment_id
        INNER JOIN students s ON s.student_id = e.student_id
        INNER JOIN courses c ON c.course_id = e.course_id
        WHERE a.attendance_date = ? AND a.status = 'A'
        ORDER BY c.course_code, s.name
        """,
        (attendance_date,),
    )
    print_rows(rows, ["roll_no", "name", "course_code", "course_name", "remarks"])


def report_monthly_summary(conn):
    month = input_required("Month (YYYY-MM): ")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Use YYYY-MM format.")
        return
    rows = conn.execute(
        """
        SELECT c.course_code, c.course_name,
               COUNT(a.attendance_id) AS total_marked,
               SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present,
               SUM(CASE WHEN a.status = 'A' THEN 1 ELSE 0 END) AS absent,
               ROUND(
                   CASE
                       WHEN COUNT(a.attendance_id) = 0 THEN 0
                       ELSE 100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.attendance_id)
                   END,
                   2
               ) AS attendance_percentage
        FROM courses c
        LEFT JOIN enrollments e ON e.course_id = c.course_id
        LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
             AND strftime('%Y-%m', a.attendance_date) = ?
        GROUP BY c.course_id
        ORDER BY c.course_code
        """,
        (month,),
    )
    print_rows(rows, ["course_code", "course_name", "total_marked", "present", "absent", "attendance_percentage"])


def reports_menu(conn):
    actions = {
        "1": report_below_threshold,
        "2": report_course_wise,
        "3": report_daily_summary,
        "4": report_absent_students,
        "5": report_monthly_summary,
    }
    while True:
        print(
            """
Reports
1. Students below attendance threshold
2. Course-wise attendance report
3. Daily attendance summary
4. Absent student report
5. Monthly attendance summary
0. Back
"""
        )
        choice = input("Choose an option: ").strip()
        if choice == "0":
            return
        action = actions.get(choice)
        if action:
            action(conn)
        else:
            print("Invalid option.")


def seed_sample_data(conn):
    students = [
        ("S001", "Aarav Sharma", "aarav@example.com", "9876543210"),
        ("S002", "Meera Rao", "meera@example.com", "9876543211"),
        ("S003", "Kabir Khan", "kabir@example.com", "9876543212"),
    ]
    courses = [
        ("PY101", "Python Basics", "Ms. Iyer"),
        ("DB201", "SQLite and SQL", "Mr. Nair"),
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO students (roll_no, name, email, phone) VALUES (?, ?, ?, ?)",
        students,
    )
    conn.executemany(
        "INSERT OR IGNORE INTO courses (course_code, course_name, trainer) VALUES (?, ?, ?)",
        courses,
    )
    conn.execute(
        """
        INSERT OR IGNORE INTO enrollments (student_id, course_id)
        SELECT s.student_id, c.course_id
        FROM students s
        CROSS JOIN courses c
        WHERE s.roll_no IN ('S001', 'S002', 'S003') AND c.course_code IN ('PY101', 'DB201')
        """
    )
    attendance_rows = [
        ("S001", "PY101", "2026-06-01", "P", None),
        ("S002", "PY101", "2026-06-01", "A", "Medical leave"),
        ("S003", "PY101", "2026-06-01", "P", None),
        ("S001", "PY101", "2026-06-02", "P", None),
        ("S002", "PY101", "2026-06-02", "A", None),
        ("S003", "PY101", "2026-06-02", "P", None),
        ("S001", "DB201", "2026-06-01", "P", None),
        ("S002", "DB201", "2026-06-01", "P", None),
        ("S003", "DB201", "2026-06-01", "A", None),
    ]
    for roll_no, code, day, status, remarks in attendance_rows:
        conn.execute(
            """
            INSERT OR IGNORE INTO attendance (enrollment_id, attendance_date, status, remarks)
            SELECT e.enrollment_id, ?, ?, ?
            FROM enrollments e
            INNER JOIN students s ON s.student_id = e.student_id
            INNER JOIN courses c ON c.course_id = e.course_id
            WHERE s.roll_no = ? AND c.course_code = ?
            """,
            (day, status, remarks, roll_no, code),
        )
    conn.commit()
    print("Sample data added.")


def main_menu(conn):
    actions = {
        "1": register_student,
        "2": list_students,
        "3": update_student,
        "4": delete_student,
        "5": create_course,
        "6": list_courses,
        "7": update_course,
        "8": delete_course,
        "9": enroll_student,
        "10": list_enrollments,
        "11": mark_attendance,
        "12": attendance_history,
        "13": attendance_percentage,
        "14": reports_menu,
        "15": seed_sample_data,
    }
    while True:
        print(
            """
Student Attendance Management System
1. Register student
2. List students
3. Update student
4. Delete student
5. Create course
6. List courses
7. Update course
8. Delete course
9. Enroll student in course
10. List enrollments
11. Mark daily attendance
12. Attendance history
13. Attendance percentage
14. Reports
15. Add sample data
0. Exit
"""
        )
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action:
            action(conn)
        else:
            print("Invalid option.")


def parse_args():
    parser = argparse.ArgumentParser(description="Student Attendance Management System")
    parser.add_argument("--db", help="SQLite database path")
    parser.add_argument("--seed", action="store_true", help="Add sample students, courses, and attendance")
    parser.add_argument("--no-menu", action="store_true", help="Initialize database and exit")
    return parser.parse_args()


def main():
    args = parse_args()
    db_path = Path(args.db) if args.db else Path(__file__).with_name(DB_FILE)
    with connect(db_path) as conn:
        init_db(conn)
        if args.seed:
            seed_sample_data(conn)
        if not args.no_menu:
            main_menu(conn)


if __name__ == "__main__":
    main()
