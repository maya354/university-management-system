ALTER TABLE exam
ADD COLUMN building varchar(1),
ADD COLUMN roomno varchar(10);
INSERT INTO room (building, roomno, capacity)
VALUES ('A', '101', 100);
INSERT INTO exam (course_id, department_id, examdate, durationhours, building, roomno)
VALUES (1, 1, '2026-06-01', 3, 'A', '101');
-- Make columns NOT NULL
ALTER TABLE exam
ALTER COLUMN building SET NOT NULL,
ALTER COLUMN roomno SET NOT NULL;

-- Add FK referencing the composite PK
ALTER TABLE exam
ADD FOREIGN KEY (building, roomno)
REFERENCES Room(building, roomno)
ON UPDATE RESTRICT
ON DELETE RESTRICT;

-- remove exam_id from reservation
ALTER TABLE reservation
DROP COLUMN exam_id;
