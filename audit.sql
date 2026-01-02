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