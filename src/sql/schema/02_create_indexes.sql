-- =====================================================
-- Additional Indexes for Performance Optimization
-- =====================================================

-- Additional composite indexes for specific query patterns

-- Index for time-series queries
CREATE INDEX IF NOT EXISTS idx_fact_time_procedure_metric 
ON fact_wait_times(time_id, procedure_id, metric_id);

-- Index for provincial comparisons
CREATE INDEX IF NOT EXISTS idx_fact_province_procedure_year 
ON fact_wait_times(province_id, procedure_id, time_id);

-- Index for outlier analysis
CREATE INDEX IF NOT EXISTS idx_fact_outlier 
ON fact_wait_times(is_outlier, indicator_result);

-- Index for reporting level queries
CREATE INDEX IF NOT EXISTS idx_fact_reporting_region 
ON fact_wait_times(reporting_level, region);

-- Index on indicator_result for range queries
CREATE INDEX IF NOT EXISTS idx_fact_indicator_result_range 
ON fact_wait_times(indicator_result, time_id);

