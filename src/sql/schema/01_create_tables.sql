-- =====================================================
-- Surgery Wait Time Analytics Database Schema
-- Star Schema Design for Data Warehouse
-- =====================================================

-- Drop existing tables if they exist (for clean setup)
DROP TABLE IF EXISTS fact_wait_times;
DROP TABLE IF EXISTS dim_province;
DROP TABLE IF EXISTS dim_procedure;
DROP TABLE IF EXISTS dim_time;
DROP TABLE IF EXISTS dim_metric;

-- =====================================================
-- Dimension Tables
-- =====================================================

-- Dimension: Province
CREATE TABLE dim_province (
    province_id INTEGER PRIMARY KEY AUTOINCREMENT,
    province_code TEXT UNIQUE NOT NULL,
    province_name TEXT NOT NULL,
    region TEXT,
    is_canada_total INTEGER DEFAULT 0, -- 1 if this is the Canada total row
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dimension: Procedure (Indicator)
CREATE TABLE dim_procedure (
    procedure_id INTEGER PRIMARY KEY AUTOINCREMENT,
    procedure_code TEXT UNIQUE NOT NULL,
    procedure_name TEXT NOT NULL,
    procedure_category TEXT, -- e.g., Cancer Surgery, Cardiac, Diagnostic
    priority_level TEXT, -- e.g., Priority 1, Priority 2
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dimension: Time (Calendar)
CREATE TABLE dim_time (
    time_id INTEGER PRIMARY KEY,
    data_year INTEGER NOT NULL,
    fiscal_year TEXT, -- Format: FY2024
    quarter INTEGER, -- 1-4
    quarter_name TEXT, -- Q1, Q2, Q3, Q4
    is_leap_year INTEGER, -- 0 or 1
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(data_year)
);

-- Dimension: Metric
CREATE TABLE dim_metric (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    metric_code TEXT UNIQUE NOT NULL,
    metric_name TEXT NOT NULL,
    unit_of_measurement TEXT NOT NULL, -- Days, Number of cases, Proportion
    is_percentile INTEGER DEFAULT 0, -- 1 for percentile metrics
    percentile_value INTEGER, -- 50, 90, etc.
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- Fact Table
-- =====================================================

-- Fact: Wait Times
CREATE TABLE fact_wait_times (
    fact_id INTEGER PRIMARY KEY AUTOINCREMENT,
    province_id INTEGER NOT NULL,
    procedure_id INTEGER NOT NULL,
    time_id INTEGER NOT NULL,
    metric_id INTEGER NOT NULL,
    reporting_level TEXT, -- Provincial, Regional
    region TEXT, -- If regional data available
    indicator_result REAL, -- The actual metric value (wait time, volume, percentage)
    is_outlier INTEGER DEFAULT 0, -- 1 if flagged as outlier
    source_system TEXT DEFAULT 'CIHI',
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (province_id) REFERENCES dim_province(province_id),
    FOREIGN KEY (procedure_id) REFERENCES dim_procedure(procedure_id),
    FOREIGN KEY (time_id) REFERENCES dim_time(time_id),
    FOREIGN KEY (metric_id) REFERENCES dim_metric(metric_id),
    -- Composite index for faster queries
    UNIQUE(province_id, procedure_id, time_id, metric_id, reporting_level, region)
);

-- =====================================================
-- Indexes for Performance
-- =====================================================

-- Fact table indexes
CREATE INDEX idx_fact_province ON fact_wait_times(province_id);
CREATE INDEX idx_fact_procedure ON fact_wait_times(procedure_id);
CREATE INDEX idx_fact_time ON fact_wait_times(time_id);
CREATE INDEX idx_fact_metric ON fact_wait_times(metric_id);
CREATE INDEX idx_fact_reporting_level ON fact_wait_times(reporting_level);
CREATE INDEX idx_fact_indicator_result ON fact_wait_times(indicator_result);
CREATE INDEX idx_fact_year_procedure ON fact_wait_times(time_id, procedure_id);
CREATE INDEX idx_fact_province_year ON fact_wait_times(province_id, time_id);

-- Composite indexes for common query patterns
CREATE INDEX idx_fact_prov_proc_time ON fact_wait_times(province_id, procedure_id, time_id);
CREATE INDEX idx_fact_time_metric ON fact_wait_times(time_id, metric_id);

-- Dimension table indexes
CREATE INDEX idx_province_name ON dim_province(province_name);
CREATE INDEX idx_procedure_name ON dim_procedure(procedure_name);
CREATE INDEX idx_time_year ON dim_time(data_year);
CREATE INDEX idx_metric_code ON dim_metric(metric_code);

-- =====================================================
-- Comments and Documentation
-- =====================================================

-- This schema implements a star schema design:
-- - Fact table: fact_wait_times (contains measures/metrics)
-- - Dimension tables: dim_province, dim_procedure, dim_time, dim_metric
-- - Foreign key relationships ensure referential integrity
-- - Indexes optimize common query patterns
-- - Audit columns track data lineage

