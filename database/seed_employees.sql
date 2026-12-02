-- HR Policy Assistant: Synthetic Employee Seed Data

-- Step 1: Insert the three managers first
INSERT INTO employees (
    employee_id, full_name, email, manager_id, department
)
VALUES
    ('MGR001', 'Alex Morgan', 'alex.morgan@example.com', NULL, 'Engineering'),
    ('MGR002', 'Jamie Wilson', 'jamie.wilson@example.com', NULL, 'Finance'),
    ('MGR003', 'Taylor Brooks', 'taylor.brooks@example.com', NULL, 'Operations');

-- Step 2: Insert the HR administrator
INSERT INTO employees (
    employee_id, full_name, email, manager_id, department
)
VALUES
    ('HR001', 'Jordan Lee', 'jordan.lee@example.com', NULL, 'Human Resources');

-- Step 3: Insert employees reporting to MGR001
INSERT INTO employees (
    employee_id, full_name, email, manager_id, department
)
VALUES
    ('EMP001', 'Casey Brown', 'casey.brown@example.com', 'MGR001', 'Engineering'),
    ('EMP002', 'Riley Davis', 'riley.davis@example.com', 'MGR001', 'Engineering'),
    ('EMP003', 'Avery Miller', 'avery.miller@example.com', 'MGR001', 'Engineering'),
    ('EMP004', 'Morgan Taylor', 'morgan.taylor@example.com', 'MGR001', 'Engineering'),
    ('EMP005', 'Quinn Anderson', 'quinn.anderson@example.com', 'MGR001', 'Engineering'),
    ('EMP006', 'Cameron Thomas', 'cameron.thomas@example.com', 'MGR001', 'Engineering');

-- Step 4: Insert employees reporting to MGR002
INSERT INTO employees (
    employee_id, full_name, email, manager_id, department
)
VALUES
    ('EMP007', 'Drew Jackson', 'drew.jackson@example.com', 'MGR002', 'Finance'),
    ('EMP008', 'Skyler White', 'skyler.white@example.com', 'MGR002', 'Finance'),
    ('EMP009', 'Reese Harris', 'reese.harris@example.com', 'MGR002', 'Finance'),
    ('EMP010', 'Parker Martin', 'parker.martin@example.com', 'MGR002', 'Finance'),
    ('EMP011', 'Rowan Clark', 'rowan.clark@example.com', 'MGR002', 'Finance');

-- Step 5: Insert employees reporting to MGR003
INSERT INTO employees (
    employee_id, full_name, email, manager_id, department
)
VALUES
    ('EMP012', 'Emerson Lewis', 'emerson.lewis@example.com', 'MGR003', 'Operations'),
    ('EMP013', 'Finley Walker', 'finley.walker@example.com', 'MGR003', 'Operations'),
    ('EMP014', 'Dakota Hall', 'dakota.hall@example.com', 'MGR003', 'Operations'),
    ('EMP015', 'Sage Allen', 'sage.allen@example.com', 'MGR003', 'Operations'),
    ('EMP016', 'Harper Young', 'harper.young@example.com', 'MGR003', 'Operations');