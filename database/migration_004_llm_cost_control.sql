BEGIN;

-- 1. Store the daily budget for each employee.
CREATE TABLE IF NOT EXISTS user_daily_budgets (
    employee_id VARCHAR(20) NOT NULL,
    budget_date DATE NOT NULL DEFAULT CURRENT_DATE,
    budget_limit_usd NUMERIC(12, 6) NOT NULL,
    reserved_usd NUMERIC(12, 6) NOT NULL DEFAULT 0,
    spent_usd NUMERIC(12, 6) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (employee_id, budget_date),

    CONSTRAINT fk_daily_budget_employee
        FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id),

    CONSTRAINT chk_budget_limit
        CHECK (budget_limit_usd > 0),

    CONSTRAINT chk_budget_reserved
        CHECK (reserved_usd >= 0),

    CONSTRAINT chk_budget_spent
        CHECK (spent_usd >= 0),

    CONSTRAINT chk_budget_total
        CHECK (reserved_usd + spent_usd <= budget_limit_usd)
);

-- 2. Record every LLM generation attempt.
CREATE TABLE IF NOT EXISTS llm_usage_logs (
    usage_id BIGSERIAL PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    input_tokens INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    thinking_tokens INTEGER NOT NULL DEFAULT 0,
    cached_tokens INTEGER NOT NULL DEFAULT 0,
    total_tokens INTEGER NOT NULL DEFAULT 0,
    estimated_cost_usd NUMERIC(12, 8) NOT NULL DEFAULT 0,
    actual_cost_usd NUMERIC(12, 8) NOT NULL DEFAULT 0,
    request_status VARCHAR(30) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_llm_usage_employee
        FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id),

    CONSTRAINT chk_llm_usage_tokens
        CHECK (
            input_tokens >= 0
            AND output_tokens >= 0
            AND thinking_tokens >= 0
            AND cached_tokens >= 0
            AND total_tokens >= 0
        ),

    CONSTRAINT chk_llm_usage_cost
        CHECK (
            estimated_cost_usd >= 0
            AND actual_cost_usd >= 0
        )
);

-- 3. Index for employee usage history.
CREATE INDEX IF NOT EXISTS idx_llm_usage_employee_date
    ON llm_usage_logs(employee_id, created_at DESC);

-- 4. Track individual budget reservations.
CREATE TABLE IF NOT EXISTS llm_budget_reservations (
    reservation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    employee_id VARCHAR(20) NOT NULL,
    budget_date DATE NOT NULL,
    reserved_cost_usd NUMERIC(12, 8) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'reserved',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_reservation_budget
        FOREIGN KEY (employee_id, budget_date)
        REFERENCES user_daily_budgets(employee_id, budget_date),

    CONSTRAINT chk_reservation_cost
        CHECK (reserved_cost_usd > 0),

    CONSTRAINT chk_reservation_status
        CHECK (status IN ('reserved', 'settled', 'released'))
);

-- 5. Index for finding active reservations.
CREATE INDEX IF NOT EXISTS idx_llm_reservations_employee_status
    ON llm_budget_reservations(employee_id, status);

COMMIT;