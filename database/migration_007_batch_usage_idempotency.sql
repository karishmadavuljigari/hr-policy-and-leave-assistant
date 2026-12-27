BEGIN;

ALTER TABLE llm_usage_logs
ADD COLUMN batch_id BIGINT,
ADD COLUMN batch_item_index INTEGER;

ALTER TABLE llm_usage_logs
ADD CONSTRAINT fk_llm_usage_batch
FOREIGN KEY (batch_id)
REFERENCES llm_batch_evaluation_jobs(batch_id);

CREATE UNIQUE INDEX uq_llm_usage_batch_item
ON llm_usage_logs(batch_id, batch_item_index)
WHERE batch_id IS NOT NULL;

COMMIT;