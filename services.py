"""Business logic and queries (no GUI code here)."""
from database import get_connection

# (minimum score, letter, grade points on a 4.0 scale)
GRADE_SCALE = [(90, "A", 4.0), (85, "A-", 3.7), (80, "B+", 3.3), (75, "B", 3.0),
               (70, "B-", 2.7), (65, "C+", 2.3), (60, "C", 2.0), (0, "F", 0.0)]


def score_to_grade(score: float):
    """Convert a numeric score to (letter, grade points)."""
    for minimum, letter, points in GRADE_SCALE:
        if score >= minimum:
            return letter, points


def calculate_gpa(grades: list) -> float:
    """Credit-hour weighted GPA from a list of grade rows."""
    total_credits = sum(g["credit_hours"] for g in grades)
    if total_credits == 0:
        return 0.0
    weighted = sum(score_to_grade(g["score"])[1] * g["credit_hours"] for g in grades)
    return round(weighted / total_credits, 2)


def get_student_by_user(user_id: int) -> dict:
    conn = get_connection()
    row = conn.execute("SELECT * FROM students WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row)


def get_student_grades(student_id: int, semester: str = None) -> list:
    sql = """SELECT c.code, c.name, c.credit_hours, e.semester, e.score
             FROM enrollments e JOIN courses c ON c.course_id = e.course_id
             WHERE e.student_id = ?"""
    params = [student_id]
    if semester and semester != "All":
        sql += " AND e.semester = ?"
        params.append(semester)
    conn = get_connection()
    rows = [dict(r) for r in conn.execute(sql + " ORDER BY e.semester, c.code", params)]
    conn.close()
    return rows


def get_semesters() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT DISTINCT semester FROM enrollments ORDER BY semester").fetchall()
    conn.close()
    return [r["semester"] for r in rows]


def get_majors() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT DISTINCT major FROM students ORDER BY major").fetchall()
    conn.close()
    return [r["major"] for r in rows]


def search_students(text: str = "", major: str = "All") -> list:
    """Search by name or student ID, filter by major; each row includes the GPA."""
    sql = """SELECT s.student_id, u.username AS code, s.full_name, s.major, s.year_level
             FROM students s JOIN users u ON u.user_id = s.user_id
             WHERE (s.full_name LIKE ? OR u.username LIKE ?)"""
    params = [f"%{text}%", f"%{text}%"]
    if major != "All":
        sql += " AND s.major = ?"
        params.append(major)
    conn = get_connection()
    students = [dict(r) for r in conn.execute(sql + " ORDER BY s.full_name", params)]
    conn.close()
    for s in students:
        s["gpa"] = calculate_gpa(get_student_grades(s["student_id"]))
    return students


def report_course_averages() -> list:
    """Report 1: average score and pass rate per course."""
    conn = get_connection()
    rows = conn.execute("""SELECT c.code, c.name, COUNT(*) AS students,
                                  ROUND(AVG(e.score), 1) AS avg_score,
                                  ROUND(100.0 * SUM(e.score >= 60) / COUNT(*), 1) AS pass_rate
                           FROM enrollments e JOIN courses c ON c.course_id = e.course_id
                           GROUP BY c.course_id ORDER BY avg_score DESC""").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def report_grade_distribution() -> dict:
    """Report 2: how many grades fall into each letter."""
    conn = get_connection()
    scores = [r["score"] for r in conn.execute("SELECT score FROM enrollments")]
    conn.close()
    dist = {letter: 0 for _, letter, _ in GRADE_SCALE}
    for score in scores:
        dist[score_to_grade(score)[0]] += 1
    return dist
