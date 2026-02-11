ALTER VIEW dbo.vw_jobs_base
AS
SELECT
    job_title,
    Location_clean,
    Sector,
    Size,
    Rating_clean,
    Company_Name,
    salary_min_k,
    salary_max_k,
    salary_avg_k
FROM dbo.data_analyst_jobs_clean
WHERE salary_avg_k IS NOT NULL;
