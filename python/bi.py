import pandas as pd
import numpy as np
import re 
df = pd.read_csv("BusinessAnalyst.csv")



df.isna().sum().sort_values(ascending=False)

df.duplicated().sum()


# Convertimos todo a texto
df['salary_text'] = df['Salary Estimate'].astype(str)
df['rating_text'] = df['Rating'].astype(str)  

# 2️Detectamos salarios
mask_salary = df['salary_text'].str.contains(r'\$|k', case=False, na=False)

# 3️Detectamos ratings
mask_rating_salary = df['salary_text'].str.fullmatch(r'[0-5](\.\d+)?')
mask_rating_col = df['rating_text'].str.fullmatch(r'[0-5](\.\d+)?')

# 4️columnas limpias
df['Salary_clean'] = pd.NA
df['Rating_clean'] = pd.NA
df['Location_clean'] = pd.NA

# salarios
df.loc[mask_salary, 'Salary_clean'] = df.loc[mask_salary, 'salary_text']

df['Salary_clean'] = df['Salary_clean'].fillna(df['index'])

# Asignamos ratings desde Salary Estimate si corresponde
df.loc[mask_rating_salary, 'Rating_clean'] = df.loc[mask_rating_salary, 'salary_text'].astype(float)

# Asignamos ratings desde la columna original Rating si corresponde
df.loc[mask_rating_col, 'Rating_clean'] = df.loc[mask_rating_col, 'rating_text'].astype(float)

# Todo lo que queda en Rating (texto) es location
mask_location = ~mask_rating_col & ~mask_salary
df.loc[mask_location, 'Location_clean'] = df.loc[mask_location, 'rating_text']

df.loc[df['Location_clean'].isna(), 'Location_clean'] = df.loc[
    df['Location_clean'].isna(), 'Location'
]

# Eliminar espacios al principio/final y normalizar guion
df['Salary_clean'] = df['Salary_clean'].str.strip().str.replace('–','-', regex=False).str.replace(r'\s*\(Glassdoor est\.\)', '', regex=True)

# Extraer min y max
salary_range = df['Salary_clean'].str.extract(r'\$(\d+)[kK]-\$(\d+)[kK]')

# Convertir a float
df['salary_min_k'] = salary_range[0].str.replace('K', '', regex=False).astype(float)*1000
df['salary_max_k'] = salary_range[1].str.replace('K', '', regex=False).astype(float)*1000

# Calcular promedio
df['salary_avg_k'] = (df['salary_min_k'] + df['salary_max_k']) / 2

# Job Description ratings a nan




mask_rating_desc = (
    df['Job Description']
    .astype(str)
    .str.match(r'.*\n\d+(\.\d+)?$', na=False)
)

mask_solo_empresa = df['Job Description'].str.count('\n') == 0                

df.loc[3692:, 'Company Name'] = np.nan


df.loc[mask_rating_desc, 'Company Name'] = df.loc[mask_rating_desc, 'Job Description'].str.split("\n").str[0]

df.loc[mask_rating_desc, 'Rating'] = df.loc[mask_rating_desc, 'Job Description'].str.split("\n").str[1].astype(float)

df['Company Name'] = df['Company Name'].str.strip()


mask_remove = mask_rating_desc | mask_solo_empresa


df.loc[mask_remove, 'Job Description'] = np.nan



# Descripciones de Job Title a Job Description
mask_move_desc = df['Job Description'].isna() & df['Job Title'].notna()


df.loc[mask_move_desc, 'Job Description'] = df.loc[mask_move_desc, 'Job Title']


df.loc[mask_move_desc, 'Job Title'] = np.nan

# Unnamed a Job Title
mask_move_unnamed = df['Job Title'].isna() & df['Unnamed: 0'].notna()
df.loc[mask_move_unnamed, 'Job Title'] = df.loc[mask_move_unnamed, 'Unnamed: 0']
df.loc[mask_move_desc, 'Unnamed: 0'] = np.nan

#Borramos Unnamed 0 e index
df = df.drop(columns=['Unnamed: 0'])
df = df.drop(columns=['index'])

# Pasamos indices de Job Title a nan
df['Job Title'] = df['Job Title'].astype(str)

# Máscara de valores que son solo números → se convierten a NaN
mask_index_titles = df['Job Title'].str.isdigit()
df.loc[mask_index_titles, 'Job Title'] = np.nan

# Máscara: Job Description de solo una línea y no vacía
mask_single_line_desc = df['Job Description'].notna() & (df['Job Description'].str.count('\n') == 0)

# Solo donde Job Title está vacío (NaN) para no sobrescribir títulos válidos
mask_move_to_title = mask_single_line_desc & df['Job Title'].isna()

# Movemos Job Description → Job Title
df.loc[mask_move_to_title, 'Job Title'] = df.loc[mask_move_to_title, 'Job Description']

# Opcional: limpiar Job Description de esas filas
df.loc[mask_move_to_title, 'Job Description'] = np.nan

# Limpiar Size

invalid_sizes = [
    "Company - Private",
    "Company - Public",
    -1,
    "-1",
    "Hospital",
    "Government",
    "Nonprofit Organization",
    "College / University",
    "Subsidiary or Business Segment"
]

df.loc[df['Size'].isin(invalid_sizes), 'Size'] = np.nan

#Rellenar Size con Location
mask_size_na = df['Size'].isna()

# Rellenamos con Location
df.loc[mask_size_na, 'Size'] = df.loc[mask_size_na, 'Location']
df.loc[df['Size'].isna(), 'Size'] = df.loc[
    df['Location'].isna(), 'Size'
]

# Limpiamos formatos ajenos a Size

mask_city_state = df['Size'].str.match(r'.+,\s*[A-Z]{2}$', na=False)

df.loc[mask_city_state, 'Size'] = np.nan

#Limpiamos Sector de -1 y de datos foráneos que no nos interesan

df['Sector'] = df['Sector'].replace([-1, '-1'], np.nan)

df.loc[3692:, 'Sector'] = np.nan

#Rellenamos Sector con Founded

df.loc[3692:, 'Sector'] = df.loc[3692:, 'Founded']
df['Sector'] = df['Sector'].replace([-1, '-1'], np.nan)

#Limpiamos Company name
df["Company Name"] = df["Company Name"].str.split("\n").str[0]


#Exportamos columnas de interés y nos deshacemos de las innecesarias para el análisis

cols_to_keep = [
    'Job Title',
    'Job Description',
    'salary_min_k',
    'salary_max_k',
    'salary_avg_k',
    'Location_clean',
    'Sector',
    'Size',
    'Rating_clean',
    'Company Name'
]

df = df[cols_to_keep]

#conversión a int de salaries
df['salary_min_k'] = pd.to_numeric(df['salary_min_k'], errors='coerce')
df['salary_max_k'] = pd.to_numeric(df['salary_max_k'], errors='coerce')
df['salary_avg_k'] = pd.to_numeric(df['salary_avg_k'], errors='coerce')

df['salary_min_k'] = df['salary_min_k'].astype('Int64')
df['salary_max_k'] = df['salary_max_k'].astype('Int64')
df['salary_avg_k'] = df['salary_avg_k'].astype('Int64')


#Exportamos a csv
df.to_csv('data_analyst_jobs_clean.csv', index=False)







