-- Seed curated manager-only policy topics

INSERT INTO policy_topics (
    topic_key,
    topic_name,
    alternative_phrases,
    document_id,
    required_role
)
VALUES
(
    'disciplinary_procedures',
    'Disciplinary Procedures',
    ARRAY[
        'disciplinary action',
        'employee misconduct',
        'workplace violations',
        'misconduct investigation',
        'breach of workplace rules',
        'disciplinary policy',
        'disciplinary policies',
        'discipline policy',
        'disciplinary process',
        'employee discipline',
        'misconduct policy'
    ],
    'POL-012',
    'manager'
),
(
    'performance_management',
    'Performance Management',
    ARRAY[
        'performance review',
        'performance improvement plan',
        'poor employee performance',
        'performance evaluation',
        'employee appraisal'
    ],
    'POL-011',
    'manager'
),
(
    'manager_leave_approval',
    'Manager Leave Approval',
    ARRAY[
        'approve employee leave',
        'reject leave request',
        'manager leave approval',
        'leave approval responsibilities',
        'review employee leave requests'
    ],
    'POL-010',
    'manager'
)
ON CONFLICT (topic_key)
DO UPDATE SET
    topic_name = EXCLUDED.topic_name,
    alternative_phrases = EXCLUDED.alternative_phrases,
    document_id = EXCLUDED.document_id,
    required_role = EXCLUDED.required_role;