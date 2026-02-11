CREATE VIEW vw_dim_company_size AS
SELECT DISTINCT
    Size
FROM dbo.data_analyst_jobs_clean
WHERE Size IS NOT NULL;
