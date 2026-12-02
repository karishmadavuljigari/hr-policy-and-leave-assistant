
BEGIN;

-- Store organisation-designated public holidays.
CREATE TABLE IF NOT EXISTS organization_holidays (
    holiday_id BIGSERIAL PRIMARY KEY,
    holiday_date DATE NOT NULL UNIQUE,
    holiday_name VARCHAR(200) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_organization_holiday_name
        CHECK (LENGTH(TRIM(holiday_name)) > 0)
);

-- Speed up searches for active holidays.
CREATE INDEX IF NOT EXISTS idx_organization_holidays_date
    ON organization_holidays(holiday_date)
    WHERE is_active = TRUE;

COMMIT;
