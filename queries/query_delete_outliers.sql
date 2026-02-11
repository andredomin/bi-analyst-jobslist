SELECT *
FROM dbo.vw_jobs_base
WHERE Company_Name = 'Staffigo Technical Services, LLC'
  AND Job_Title LIKE '%2%';

DELETE FROM dbo.vw_jobs_base
WHERE Company_Name = 'Staffigo Technical Services, LLC'
  AND Job_Title LIKE '%2%';