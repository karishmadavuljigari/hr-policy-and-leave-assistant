-- Migration 001: Add the policy topic registry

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

CREATE INDEX IF NOT EXISTS idx_policy_topics_document
    ON policy_topics(document_id);