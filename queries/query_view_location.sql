CREATE VIEW vw_dim_location AS
SELECT DISTINCT
    Location_clean
FROM dbo.data_analyst_jobs_clean
WHERE Location_clean IS NOT NULL;

