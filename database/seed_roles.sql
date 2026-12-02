-- HR Policy Assistant: Assign roles to synthetic employees

-- Step 1: Assign the manager role
INSERT INTO user_roles (user_id, role)
VALUES
    ('MGR001', 'manager'),
    ('MGR002', 'manager'),
    ('MGR003', 'manager');

-- Step 2: Assign the HR administrator role
INSERT INTO user_roles (user_id, role)
VALUES
    ('HR001', 'hr_admin');

-- Step 3: Assign the employee role
INSERT INTO user_roles (user_id, role)
VALUES
    ('EMP001', 'employee'),
    ('EMP002', 'employee'),
    ('EMP003', 'employee'),
    ('EMP004', 'employee'),
    ('EMP005', 'employee'),
    ('EMP006', 'employee'),
    ('EMP007', 'employee'),
    ('EMP008', 'employee'),
    ('EMP009', 'employee'),
    ('EMP010', 'employee'),
    ('EMP011', 'employee'),
    ('EMP012', 'employee'),
    ('EMP013', 'employee'),
    ('EMP014', 'employee'),
    ('EMP015', 'employee'),
    ('EMP016', 'employee');