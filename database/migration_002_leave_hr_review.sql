
BEGIN;

-- Remove the old status restriction.
ALTER TABLE leave_requests
DROP CONSTRAINT chk_leave_request_status;

-- Remove the old decision consistency rule.
ALTER TABLE leave_requests
DROP CONSTRAINT chk_leave_request_decision;

-- Allow HR_REVIEW as an additional request status.
ALTER TABLE leave_requests
ADD CONSTRAINT chk_leave_request_status
CHECK (
    status IN (
        'PENDING',
        'HR_REVIEW',
        'APPROVED',
        'REJECTED'
    )
);

-- HR_REVIEW and PENDING have no final decision.
-- APPROVED requires a decision maker and timestamp.
-- REJECTED additionally requires a reason.
ALTER TABLE leave_requests
ADD CONSTRAINT chk_leave_request_decision
CHECK (
    (
        status IN ('PENDING', 'HR_REVIEW')
        AND decided_at IS NULL
        AND decided_by IS NULL
    )
    OR
    (
        status = 'APPROVED'
        AND decided_at IS NOT NULL
        AND decided_by IS NOT NULL
    )
    OR
    (
        status = 'REJECTED'
        AND decided_at IS NOT NULL
        AND decided_by IS NOT NULL
        AND LENGTH(TRIM(COALESCE(decision_reason, ''))) > 0
    )
);

COMMIT;
