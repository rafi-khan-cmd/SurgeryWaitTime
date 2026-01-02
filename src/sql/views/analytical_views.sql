-- =====================================================
-- Analytical Views for Surgery Wait Time Analytics
-- Comprehensive views for Power BI and analytical queries
-- =====================================================

-- View: Wait Time Summary
-- Multi-level aggregations with statistical measures
CREATE VIEW IF NOT EXISTS v_wait_time_summary AS
SELECT 
    p.province_name,
    pr.procedure_name,
    pr.procedure_category,
    t.data_year,
    m.metric_name,
    m.unit_of_measurement,
    COUNT(*) as record_count,
    AVG(f.indicator_result) as avg_value,
    MIN(f.indicator_result) as min_value,
    MAX(f.indicator_result) as max_value,
    MEDIAN(f.indicator_result) as median_value,
    -- Percentiles (approximate using NTILE)
    (SELECT indicator_result FROM fact_wait_times f2
     WHERE f2.province_id = f.province_id 
     AND f2.procedure_id = f.procedure_id 
     AND f2.time_id = f.time_id
     AND f2.metric_id = f.metric_id
     ORDER BY indicator_result
     LIMIT 1 OFFSET (SELECT COUNT(*)/2 FROM fact_wait_times f3 
                     WHERE f3.province_id = f.province_id 
                     AND f3.procedure_id = f.procedure_id 
                     AND f3.time_id = f.time_id 
                     AND f3.metric_id = f.metric_id)) as p50_value
FROM fact_wait_times f
JOIN dim_province p ON f.province_id = p.province_id
JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
JOIN dim_time t ON f.time_id = t.time_id
JOIN dim_metric m ON f.metric_id = m.metric_id
WHERE f.indicator_result IS NOT NULL
GROUP BY p.province_name, pr.procedure_name, pr.procedure_category, t.data_year, m.metric_name, m.unit_of_measurement;

-- View: Provincial Comparison
-- Cross-province benchmarking with statistical measures
CREATE VIEW IF NOT EXISTS v_provincial_comparison AS
SELECT 
    p.province_name,
    pr.procedure_name,
    m.metric_name,
    t.data_year,
    AVG(f.indicator_result) as avg_value,
    MIN(f.indicator_result) as min_value,
    MAX(f.indicator_result) as max_value,
    COUNT(*) as record_count,
    -- Rank by average value
    RANK() OVER (PARTITION BY pr.procedure_name, m.metric_name, t.data_year 
                 ORDER BY AVG(f.indicator_result)) as province_rank
FROM fact_wait_times f
JOIN dim_province p ON f.province_id = p.province_id
JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
JOIN dim_time t ON f.time_id = t.time_id
JOIN dim_metric m ON f.metric_id = m.metric_id
WHERE f.indicator_result IS NOT NULL
  AND p.is_canada_total = 0  -- Exclude Canada total for comparisons
GROUP BY p.province_name, pr.procedure_name, m.metric_name, t.data_year;

-- View: Trend Analysis
-- Time series with moving averages and period-over-period calculations
CREATE VIEW IF NOT EXISTS v_trend_analysis AS
WITH yearly_aggregates AS (
    SELECT 
        p.province_name,
        pr.procedure_name,
        m.metric_name,
        t.data_year,
        AVG(f.indicator_result) as avg_value,
        COUNT(*) as record_count
    FROM fact_wait_times f
    JOIN dim_province p ON f.province_id = p.province_id
    JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
    JOIN dim_time t ON f.time_id = t.time_id
    JOIN dim_metric m ON f.metric_id = m.metric_id
    WHERE f.indicator_result IS NOT NULL
    GROUP BY p.province_name, pr.procedure_name, m.metric_name, t.data_year
)
SELECT 
    province_name,
    procedure_name,
    metric_name,
    data_year,
    avg_value,
    record_count,
    -- Previous year value
    LAG(avg_value, 1) OVER (
        PARTITION BY province_name, procedure_name, metric_name 
        ORDER BY data_year
    ) as prev_year_value,
    -- Year-over-year change
    avg_value - LAG(avg_value, 1) OVER (
        PARTITION BY province_name, procedure_name, metric_name 
        ORDER BY data_year
    ) as yoy_change,
    -- Year-over-year percentage change
    CASE 
        WHEN LAG(avg_value, 1) OVER (
            PARTITION BY province_name, procedure_name, metric_name 
            ORDER BY data_year
        ) > 0 
        THEN ((avg_value - LAG(avg_value, 1) OVER (
            PARTITION BY province_name, procedure_name, metric_name 
            ORDER BY data_year
        )) / LAG(avg_value, 1) OVER (
            PARTITION BY province_name, procedure_name, metric_name 
            ORDER BY data_year
        )) * 100
        ELSE NULL
    END as yoy_percent_change,
    -- Moving average (3-year)
    AVG(avg_value) OVER (
        PARTITION BY province_name, procedure_name, metric_name 
        ORDER BY data_year 
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) as moving_avg_3yr
FROM yearly_aggregates;

-- View: Procedure Rankings
-- Rankings with percentile calculations and quartile classifications
CREATE VIEW IF NOT EXISTS v_procedure_rankings AS
WITH procedure_stats AS (
    SELECT 
        pr.procedure_name,
        pr.procedure_category,
        m.metric_name,
        AVG(f.indicator_result) as avg_value,
        MIN(f.indicator_result) as min_value,
        MAX(f.indicator_result) as max_value,
        COUNT(*) as record_count
    FROM fact_wait_times f
    JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
    JOIN dim_metric m ON f.metric_id = m.metric_id
    WHERE f.indicator_result IS NOT NULL
      AND m.metric_name = '50th_Percentile'  -- Focus on median wait times
    GROUP BY pr.procedure_name, pr.procedure_category, m.metric_name
)
SELECT 
    procedure_name,
    procedure_category,
    metric_name,
    avg_value,
    min_value,
    max_value,
    record_count,
    -- Rank procedures by average wait time
    RANK() OVER (ORDER BY avg_value DESC) as rank_by_avg_wait_time,
    -- Quartile classification
    NTILE(4) OVER (ORDER BY avg_value DESC) as quartile
FROM procedure_stats
ORDER BY avg_value DESC;

-- View: Target Compliance
-- Performance against targets with gap analysis
CREATE VIEW IF NOT EXISTS v_target_compliance AS
SELECT 
    p.province_name,
    pr.procedure_name,
    m.metric_name,
    t.data_year,
    AVG(f.indicator_result) as actual_value,
    COUNT(*) as record_count,
    -- Benchmark targets (example: 50th percentile < 30 days, 90th percentile < 90 days)
    CASE 
        WHEN m.metric_name = '50th_Percentile' THEN 30
        WHEN m.metric_name = '90th_Percentile' THEN 90
        WHEN m.metric_name = 'Percent_Meeting_Benchmark' THEN 80
        ELSE NULL
    END as target_value,
    CASE 
        WHEN m.metric_name = '50th_Percentile' AND AVG(f.indicator_result) <= 30 THEN 1
        WHEN m.metric_name = '90th_Percentile' AND AVG(f.indicator_result) <= 90 THEN 1
        WHEN m.metric_name = 'Percent_Meeting_Benchmark' AND AVG(f.indicator_result) >= 80 THEN 1
        ELSE 0
    END as meets_target,
    -- Gap analysis
    CASE 
        WHEN m.metric_name IN ('50th_Percentile', '90th_Percentile') 
        THEN AVG(f.indicator_result) - CASE 
            WHEN m.metric_name = '50th_Percentile' THEN 30
            WHEN m.metric_name = '90th_Percentile' THEN 90
            ELSE NULL
        END
        WHEN m.metric_name = 'Percent_Meeting_Benchmark'
        THEN CASE 
            WHEN m.metric_name = 'Percent_Meeting_Benchmark' THEN 80
            ELSE NULL
        END - AVG(f.indicator_result)
        ELSE NULL
    END as gap_from_target
FROM fact_wait_times f
JOIN dim_province p ON f.province_id = p.province_id
JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
JOIN dim_time t ON f.time_id = t.time_id
JOIN dim_metric m ON f.metric_id = m.metric_id
WHERE f.indicator_result IS NOT NULL
GROUP BY p.province_name, pr.procedure_name, m.metric_name, t.data_year;

-- View: Statistical Summary
-- Pre-calculated statistical measures
CREATE VIEW IF NOT EXISTS v_statistical_summary AS
SELECT 
    p.province_name,
    pr.procedure_name,
    m.metric_name,
    COUNT(*) as sample_size,
    AVG(f.indicator_result) as mean_value,
    -- Using subquery for median (SQLite doesn't have native MEDIAN)
    (SELECT indicator_result FROM fact_wait_times f2
     WHERE f2.province_id = f.province_id 
     AND f2.procedure_id = f.procedure_id 
     AND f2.metric_id = f.metric_id
     ORDER BY indicator_result
     LIMIT 1 OFFSET (SELECT (COUNT(*)-1)/2 FROM fact_wait_times f3 
                     WHERE f3.province_id = f.province_id 
                     AND f3.procedure_id = f.procedure_id 
                     AND f3.metric_id = f.metric_id)) as median_value,
    MIN(f.indicator_result) as min_value,
    MAX(f.indicator_result) as max_value,
    MAX(f.indicator_result) - MIN(f.indicator_result) as range_value,
    -- Standard deviation (approximate)
    SQRT(AVG(f.indicator_result * f.indicator_result) - AVG(f.indicator_result) * AVG(f.indicator_result)) as std_dev
FROM fact_wait_times f
JOIN dim_province p ON f.province_id = p.province_id
JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
JOIN dim_metric m ON f.metric_id = m.metric_id
WHERE f.indicator_result IS NOT NULL
GROUP BY p.province_name, pr.procedure_name, m.metric_name;

-- View: Wait Time Distribution
-- Distribution analysis with binning
CREATE VIEW IF NOT EXISTS v_wait_time_distribution AS
SELECT 
    p.province_name,
    pr.procedure_name,
    m.metric_name,
    t.data_year,
    f.indicator_result,
    -- Create bins for distribution analysis
    CASE 
        WHEN f.indicator_result < 30 THEN '0-29 days'
        WHEN f.indicator_result < 60 THEN '30-59 days'
        WHEN f.indicator_result < 90 THEN '60-89 days'
        WHEN f.indicator_result < 180 THEN '90-179 days'
        WHEN f.indicator_result < 365 THEN '180-364 days'
        ELSE '365+ days'
    END as wait_time_bin,
    f.is_outlier
FROM fact_wait_times f
JOIN dim_province p ON f.province_id = p.province_id
JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
JOIN dim_time t ON f.time_id = t.time_id
JOIN dim_metric m ON f.metric_id = m.metric_id
WHERE f.indicator_result IS NOT NULL
  AND m.unit_of_measurement = 'Days';

-- View: Outlier Analysis
-- Identified outliers with flags
CREATE VIEW IF NOT EXISTS v_outlier_analysis AS
SELECT 
    p.province_name,
    pr.procedure_name,
    m.metric_name,
    t.data_year,
    f.indicator_result,
    f.is_outlier,
    -- Calculate z-score for outliers
    (f.indicator_result - (SELECT AVG(f2.indicator_result) 
                           FROM fact_wait_times f2 
                           WHERE f2.procedure_id = f.procedure_id 
                           AND f2.metric_id = f.metric_id)) /
    NULLIF((SELECT SQRT(AVG(f3.indicator_result * f3.indicator_result) - 
                        AVG(f3.indicator_result) * AVG(f3.indicator_result))
            FROM fact_wait_times f3 
            WHERE f3.procedure_id = f.procedure_id 
            AND f3.metric_id = f.metric_id), 0) as z_score
FROM fact_wait_times f
JOIN dim_province p ON f.province_id = p.province_id
JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
JOIN dim_time t ON f.time_id = t.time_id
JOIN dim_metric m ON f.metric_id = m.metric_id
WHERE f.indicator_result IS NOT NULL
  AND f.is_outlier = 1
ORDER BY ABS(z_score) DESC;

-- View: Simple Wait Time Summary (for Power BI - simplified)
-- Simplified view optimized for Power BI connections
CREATE VIEW IF NOT EXISTS v_wait_times_powerbi AS
SELECT 
    f.fact_id,
    p.province_name,
    p.province_code,
    pr.procedure_name,
    pr.procedure_category,
    t.data_year,
    t.fiscal_year,
    t.quarter,
    m.metric_name,
    m.unit_of_measurement,
    f.indicator_result,
    f.reporting_level,
    f.region,
    f.is_outlier,
    f.created_date
FROM fact_wait_times f
JOIN dim_province p ON f.province_id = p.province_id
JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
JOIN dim_time t ON f.time_id = t.time_id
JOIN dim_metric m ON f.metric_id = m.metric_id
WHERE f.indicator_result IS NOT NULL;

