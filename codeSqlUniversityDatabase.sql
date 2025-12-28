-----file Sql of University-database-----
-- Department
CREATE TABLE Department (
    DepartmentID SERIAL PRIMARY KEY,
    Name VARCHAR(25) NOT NULL UNIQUE
);
-- Student
CREATE TABLE Student (
    StudentID SERIAL PRIMARY KEY,
    LastName VARCHAR(25) NOT NULL,
    FirstName VARCHAR(25) NOT NULL,
    DOB DATE NOT NULL,
    Address VARCHAR(50),
    City VARCHAR(25),
    ZipCode VARCHAR(9),
    Phone VARCHAR(10),
    Fax VARCHAR(10),
    Email VARCHAR(100),
    Section VARCHAR(5),
    GroupName VARCHAR(5)
);

-- Course (Weak Entity)
CREATE TABLE Course (
    course_id SERIAL NOT NULL,
    department_id INT NOT NULL,
    Name VARCHAR(60) NOT NULL,
    Description VARCHAR(1000),
    PRIMARY KEY (course_id, department_id),
    FOREIGN KEY (department_id) REFERENCES Department(department_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
);
-- CourseActivity (Lecture mandatory, TD/TP optional)
CREATE TABLE CourseActivity (
    CourseID INT NOT NULL,
    DepartmentID INT NOT NULL,
    ActivityName VARCHAR(20) NOT NULL CHECK (ActivityName IN ('Lecture','TD','TP')),
    Hours INT NOT N
ULL CHECK (Hours > 0),
    PRIMARY KEY (CourseID, DepartmentID, ActivityName),
    FOREIGN KEY (CourseID, DepartmentID) REFERENCES Course(CourseID, DepartmentID)
        ON DELETE CASCADE ON UPDATE CASCADE
);
-- Exam (Strong Entity)
CREATE TABLE Exam (
    Exam_id SERIAL PRIMARY KEY,
    course_id INT NOT NULL,
    Department_id INT NOT NULL,
    ExamDate DATE NOT NULL,
    DurationHours INT NOT NULL CHECK (DurationHours > 0),
    FOREIGN KEY (course_id, Department_id) REFERENCES Course(course_id, Department_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);
-- Instructor
CREATE TABLE Instructor (
    InstructorID SERIAL PRIMARY KEY,
    DepartmentID INT NOT NULL,
    LastName VARCHAR(25) NOT NULL,
    FirstName VARCHAR(25) NOT NULL,
    Rank VARCHAR(25) CHECK (Rank IN ('Substitute','MCB','MCA','PROF')),
    Phone VARCHAR(10),
    Fax VARCHAR(10),
    Email VARCHAR(100),
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID)
        ON DELETE RESTRICT ON UPDATE RESTRICT
);
CREATE TABLE Enrollment (
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    department_id INT NOT NULL,
    enrollment_date DATE NOT NULL DEFAULT CURRENT_DATE,

    PRIMARY KEY (student_id, course_id, department_id),

    FOREIGN KEY (student_id)
        REFERENCES Student(student_id)
        ON DELETE CASCADE,

    FOREIGN KEY (course_id, department_id)
        REFERENCES Course(course_id, department_id)
        ON DELETE CASCADE
);



CREATE TABLE Marks (
    mark_id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES student(student_id),
    course_id INTEGER NOT NULL,
    department_id INTEGER NOT NULL,
    mark_value INTEGER CHECK (mark_value BETWEEN 0 AND 20),
    mark_date DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT fk_course
        FOREIGN KEY (course_id, department_id)
        REFERENCES course(course_id, department_id)
        ON DELETE CASCADE
);

-- Create Audit Log table
CREATE TABLE Audit_Log (
    log_id SERIAL PRIMARY KEY,
    table_name VARCHAR(50) NOT NULL,
    operation_type VARCHAR(10) NOT NULL,
    operation_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

-- Create the audit function
CREATE OR REPLACE FUNCTION audit_changes() 
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO Audit_Log(table_name, operation_type, description)
    VALUES (
        TG_TABLE_NAME,
        TG_OP,
        'A statement-level DML operation occurred on ' || TG_TABLE_NAME
    );
    RETURN NULL;   
END;
$$ LANGUAGE plpgsql;

-- Attach trigger to Marks table
CREATE TRIGGER trg_audit_marks
AFTER INSERT OR UPDATE OR DELETE
ON Marks
FOR EACH STATEMENT
EXECUTE FUNCTION audit_changes();

-- Attach trigger to Attendance table
CREATE TRIGGER trg_audit_attendance
AFTER INSERT OR UPDATE OR DELETE
ON Attendance
FOR EACH STATEMENT
EXECUTE FUNCTION audit_changes();


