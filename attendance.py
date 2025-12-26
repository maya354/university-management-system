from db import get_connection

def add_attendance(student_id, course_id, department_id, activityname, attdate, present):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT add_attendance(%s, %s, %s, %s, %s, %s);
    """, (student_id, course_id, department_id, activityname, attdate, present))
    conn.commit()
    cur.close()
    conn.close()









