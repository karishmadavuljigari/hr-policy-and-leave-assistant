
-- Table 1: Store employee information
CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(20) PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    manager_id VARCHAR(20),
    department VARCHAR(100),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_employee_manager
        FOREIGN KEY (manager_id)
        REFERENCES employees(employee_id),

    CONSTRAINT chk_employee_not_own_manager
        CHECK (manager_id IS NULL OR manager_id <> employee_id)
);


-- Table 2: Store secure employee login credentials
CREATE TABLE IF NOT EXISTS user_credentials (
    employee_id VARCHAR(20) PRIMARY KEY,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_user_credentials_employee
        FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id)
        ON DELETE CASCADE
);


-- Table 3: Store employee roles and access levels
CREATE TABLE IF NOT EXISTS user_roles (
    user_id VARCHAR(20) PRIMARY KEY,
    role VARCHAR(20) NOT NULL,
    assigned_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_user_role_employee
        FOREIGN KEY (user_id)
        REFERENCES employees(employee_id),

    CONSTRAINT chk_user_role
        CHECK (role IN ('employee', 'manager', 'hr_admin'))
);


-- Table 4: Store HR policy document metadata
CREATE TABLE IF NOT EXISTS policy_documents (
    document_id VARCHAR(30) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    version VARCHAR(30) NOT NULL,
    effective_date DATE NOT NULL,
    access_level VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_policy_access_level
        CHECK (access_level IN ('employee', 'manager')),

    CONSTRAINT chk_policy_status
        CHECK (status IN ('active', 'retired')),

    CONSTRAINT uq_policy_document_version
        UNIQUE (filename, version),

    CONSTRAINT uq_policy_document_access
        UNIQUE (document_id, access_level)
);


-- Table 5: Classify policy topics and their minimum access roles
CREATE TABLE IF NOT EXISTS policy_topics (
    topic_id BIGSERIAL PRIMARY KEY,
    topic_key VARCHAR(100) NOT NULL UNIQUE,
    topic_name VARCHAR(200) NOT NULL,
    alternative_phrases TEXT[] NOT NULL DEFAULT '{}',
    document_id VARCHAR(30) NOT NULL,
    required_role VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_policy_topic_document
        FOREIGN KEY (document_id)
        REFERENCES policy_documents(document_id),

    CONSTRAINT chk_policy_topic_role
        CHECK (required_role IN ('employee', 'manager', 'hr_admin')),

    CONSTRAINT chk_policy_topic_phrases
        CHECK (CARDINALITY(alternative_phrases) > 0)
);


-- Find topics associated with a policy document
CREATE INDEX IF NOT EXISTS idx_policy_topics_document
    ON policy_topics(document_id);


-- Table: Store organisation-designated public holidays
CREATE TABLE IF NOT EXISTS organization_holidays (
    holiday_id BIGSERIAL PRIMARY KEY,
    holiday_date DATE NOT NULL UNIQUE,
    holiday_name VARCHAR(200) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_organization_holiday_name
        CHECK (LENGTH(TRIM(holiday_name)) > 0)
);

-- Find active holidays within a date range
CREATE INDEX IF NOT EXISTS idx_organization_holidays_date
    ON organization_holidays(holiday_date)
    WHERE is_active = TRUE;



-- Table 6: Store searchable sections of HR policy documents
CREATE TABLE IF NOT EXISTS policy_chunks (
    chunk_id BIGSERIAL PRIMARY KEY,
    document_id VARCHAR(30) NOT NULL,
    chunk_index INTEGER NOT NULL,
    section VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    access_level VARCHAR(20) NOT NULL,
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_chunk_policy_document
        FOREIGN KEY (document_id, access_level)
        REFERENCES policy_documents(document_id, access_level),

    CONSTRAINT uq_policy_chunk_position
        UNIQUE (document_id, chunk_index),

    CONSTRAINT chk_chunk_index
        CHECK (chunk_index >= 0),

    CONSTRAINT chk_chunk_section
        CHECK (LENGTH(TRIM(section)) > 0),

    CONSTRAINT chk_chunk_content
        CHECK (LENGTH(TRIM(content)) > 0)
);


-- Table 7: Store employee leave balances
CREATE TABLE IF NOT EXISTS leave_balances (
    balance_id BIGSERIAL PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL,
    leave_type VARCHAR(30) NOT NULL,
    total_days NUMERIC(6,2) NOT NULL,
    used_days NUMERIC(6,2) NOT NULL DEFAULT 0,
    available_days NUMERIC(6,2)
        GENERATED ALWAYS AS (total_days - used_days) STORED,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_leave_balance_employee
        FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id),

    CONSTRAINT uq_employee_leave_type
        UNIQUE (employee_id, leave_type),

    CONSTRAINT chk_leave_total_days
        CHECK (total_days >= 0),

    CONSTRAINT chk_leave_used_days
        CHECK (used_days >= 0 AND used_days <= total_days),

    CONSTRAINT chk_leave_type
        CHECK (leave_type IN ('earned', 'sick', 'casual'))
);


-- Table 8: Track employee leave requests and manager decisions
CREATE TABLE IF NOT EXISTS leave_requests (
    request_id BIGSERIAL PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL,
    manager_id VARCHAR(20) NOT NULL,
    leave_type VARCHAR(30) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    number_of_days NUMERIC(6,2) NOT NULL,
    reason TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    decided_at TIMESTAMPTZ,
    decided_by VARCHAR(20),
    decision_reason TEXT,

    CONSTRAINT fk_leave_request_employee
        FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id),

    CONSTRAINT fk_leave_request_manager
        FOREIGN KEY (manager_id)
        REFERENCES employees(employee_id),

    CONSTRAINT fk_leave_request_decider
        FOREIGN KEY (decided_by)
        REFERENCES employees(employee_id),

    CONSTRAINT chk_leave_request_type
        CHECK (leave_type IN ('earned', 'sick', 'casual')),

    CONSTRAINT chk_leave_request_dates
        CHECK (end_date >= start_date),

    CONSTRAINT chk_leave_request_days
        CHECK (number_of_days > 0),

    -- HR_REVIEW is used when a request needs HR attention.
    CONSTRAINT chk_leave_request_status
        CHECK (
            status IN (
                'PENDING',
                'HR_REVIEW',
                'APPROVED',
                'REJECTED'
            )
        ),

    -- Pending and HR review requests have no final decision.
    -- Approved requests must record the decision maker and time.
    -- Rejected requests must also record a rejection reason.
    CONSTRAINT chk_leave_request_decision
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
        )
);


-- Table 9: Record important application activities
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id BIGSERIAL PRIMARY KEY,
    actor_id VARCHAR(20),
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id VARCHAR(100),
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_audit_actor
        FOREIGN KEY (actor_id)
        REFERENCES employees(employee_id)
);


-- Database indexes: Improve frequently used searches

-- Find employees by their manager
CREATE INDEX IF NOT EXISTS idx_employees_manager
    ON employees(manager_id);

-- Find active or retired policies by effective date
CREATE INDEX IF NOT EXISTS idx_policy_documents_status_date
    ON policy_documents(status, effective_date);

-- Find chunks belonging to a policy document
CREATE INDEX IF NOT EXISTS idx_policy_chunks_document
    ON policy_chunks(document_id, chunk_index);

-- Find an employee's recent leave requests
CREATE INDEX IF NOT EXISTS idx_leave_requests_employee_date
    ON leave_requests(employee_id, submitted_at DESC);

-- Find pending or HR-review requests assigned to a manager
CREATE INDEX IF NOT EXISTS idx_leave_requests_manager_status
    ON leave_requests(manager_id, status);

-- Find audit records for a particular entity
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity
    ON audit_logs(entity_type, entity_id);
