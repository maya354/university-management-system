from db import get_connection

def add_mark(student_id, course_id, department_id, activityname, evaluationtype, markvalue):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT add_mark(%s, %s, %s, %s::text, %s::text, %s::numeric);
    """, (int(student_id), int(course_id), int(department_id), str(activityname), str(evaluationtype), float(markvalue)))
    conn.commit()
    cur.close()
    conn.close()

def avg_mark_student(student_id, course_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT avg_mark_student(%s, %s);", (student_id, course_id))
    avg = cur.fetchone()[0]
    cur.close()
    conn.close()
    return avg

def failed_module(student_id, course_id, threshold):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT failed_module(%s, %s, %s);",  (student_id, course_id, threshold))
    result = cur.fetchone()[0]
    cur.close()
    conn.close()
    return result

def eligible_resit(course_id, threshold):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM eligible_resit(%s, %s);", (course_id, threshold))
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

def disqualifying_marks(course_id, threshold):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM disqualifying_marks(%s::integer, %s::numeric);", (course_id, threshold))
    result = cur.fetchall()
    cur.close()
    conn.close()
    return result

def avg_marks_course_group(course_id, group_id):
    """
    Returns a list of tuples: (student_id, group_id, section_id, avg_mark)
    for the given course and group. Group ID is a string.
    """
    results = []
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM avg_marks_course_group(%s);", (course_id,))
        all_results = cur.fetchall()
        
        results = [r for r in all_results if r[1] == group_id] #keeps only the ones that match the group
        cur.close()
        conn.close()
    except Exception as e:
        print("Error fetching average marks:", str(e))

    return results



def students_failed(course_id, threshold):
    """
    Returns a list of students who failed a course based on the threshold.
    """
    results = []
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM students_failed(%s::integer, %s::numeric);", (course_id, threshold))
        results = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as e:
        print("Error fetching students failed:", str(e))

    return results


def students_excluded(course_id, mark_threshold, min_attendance):
    """
    Returns a list of students excluded based on mark threshold and minimum attendance.
    """
    results = []
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM students_excluded(%s::integer, %s::numeric, %s::integer);",
            (course_id, mark_threshold, min_attendance)
        )
        results = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as e:
        print("Error fetching students excluded:", str(e))

    return results
