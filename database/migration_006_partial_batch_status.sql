BEGIN;

ALTER TABLE llm_batch_evaluation_jobs
DROP CONSTRAINT chk_batch_status;

ALTER TABLE llm_batch_evaluation_jobs
ADD CONSTRAINT chk_batch_status
CHECK (
    status IN (
        'submitted',
        'running',
        'succeeded',
        'partially_succeeded',
        'failed',
        'cancelled',
        'expired'
    )
);

COMMIT;