CREATE VIEW vw_dim_sector AS
SELECT DISTINCT
    Sector
FROM dbo.data_analyst_jobs_clean
WHERE Sector IS NOT NULL;
