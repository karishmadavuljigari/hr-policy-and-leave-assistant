-- HR Policy Assistant: Generate synthetic leave balances

INSERT INTO leave_balances (
    employee_id,
    leave_type,
    total_days,
    used_days
)
SELECT
    e.employee_id,
    l.leave_type,
    l.total_days,
    0
FROM employees AS e
CROSS JOIN (
    VALUES
        ('earned', 20::NUMERIC),
        ('sick', 10::NUMERIC),
        ('casual', 8::NUMERIC)
) AS l(leave_type, total_days);