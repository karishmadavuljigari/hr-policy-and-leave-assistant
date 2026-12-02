-- HR Policy Assistant: Register synthetic policy documents

INSERT INTO policy_documents (
    document_id,
    title,
    filename,
    version,
    effective_date,
    access_level,
    status
)
VALUES
    (
        'POL-001',
        'Earned Leave Policy',
        'earned_leave_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-002',
        'Sick Leave Policy',
        'sick_leave_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-003',
        'Casual Leave Policy',
        'casual_leave_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-004',
        'Leave Application Process',
        'leave_application_process.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-005',
        'Leave Cancellation Policy',
        'leave_cancellation_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-006',
        'Attendance Policy',
        'attendance_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-007',
        'Remote Work Policy',
        'remote_work_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-008',
        'Holiday Policy',
        'holiday_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-009',
        'Travel Reimbursement Policy',
        'travel_reimbursement_policy.md',
        '1.0',
        '2026-01-01',
        'employee',
        'active'
    ),
    (
        'POL-010',
        'Manager Leave Approval Guide',
        'manager_leave_approval_guide.md',
        '1.0',
        '2026-01-01',
        'manager',
        'active'
    ),
    (
        'POL-011',
        'Employee Performance Management Guide',
        'performance_management_guide.md',
        '1.0',
        '2026-01-01',
        'manager',
        'active'
    ),
    (
        'POL-012',
        'Disciplinary Procedures Guide',
        'disciplinary_procedures_guide.md',
        '1.0',
        '2026-01-01',
        'manager',
        'active'
    );