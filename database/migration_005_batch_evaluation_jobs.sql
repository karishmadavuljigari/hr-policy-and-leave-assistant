
BEGIN;

CREATE TABLE IF NOT EXISTS llm_batch_evaluation_jobs (
    batch_id BIGSERIAL PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL,
    reservation_id UUID NOT NULL UNIQUE,
    gemini_job_name VARCHAR(255) NOT NULL UNIQUE,
    model_name VARCHAR(100) NOT NULL,
    question_count INTEGER NOT NULL,
    estimated_cost_usd NUMERIC(12, 8) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'submitted',
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_batch_employee
        FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id),

    CONSTRAINT fk_batch_reservation
        FOREIGN KEY (reservation_id)
        REFERENCES llm_budget_reservations(reservation_id),

    CONSTRAINT chk_batch_question_count
        CHECK (question_count > 0),

    CONSTRAINT chk_batch_estimated_cost
        CHECK (estimated_cost_usd >= 0),

    CONSTRAINT chk_batch_status
        CHECK (
            status IN (
                'submitted',
                'running',
                'succeeded',
                'failed',
                'cancelled',
                'expired'
            )
        )
);

CREATE INDEX IF NOT EXISTS idx_batch_jobs_employee_status
    ON llm_batch_evaluation_jobs(employee_id, status);

COMMIT;
