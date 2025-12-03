#  Análisis de Temperaturas Globales (2019-2023)

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18.1-336791.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Proyecto de Ciencia de Datos que analiza patrones de temperatura en 10 ciudades principales del mundo durante el período 2019-2023, implementando un pipeline completo de ETL y análisis exploratorio siguiendo la metodología CRISP-DM.

---

##  Tabla de Contenidos

- [Descripción del Proyecto](#-descripción-del-proyecto)
- [Metodología CRISP-DM](#-metodología-crisp-dm)
- [Arquitectura del Sistema](#️-arquitectura-del-sistema)
- [Instalación](#-instalación)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Uso](#-uso)
- [Resultados y Hallazgos](#-resultados-y-hallazgos)
- [Tecnologías Utilizadas](#-tecnologías-utilizadas)
- [Contribuciones](#-contribuciones)
- [Licencia](#-licencia)
- [Contacto](#-contacto)

---

##  Descripción del Proyecto

### Pregunta de Investigación

**"¿Qué ciudades han experimentado los mayores cambios de temperatura en los últimos 5 años y existe un patrón estacional consistente?"**

### Objetivos

1. Diseñar y implementar un pipeline ETL robusto
2. Conectar múltiples fuentes de datos heterogéneas (API + CSV + PostgreSQL)
3. Realizar análisis exploratorio de series temporales
4. Identificar patrones estacionales y tendencias de calentamiento
5. Comunicar hallazgos de forma clara y reproducible

### Ciudades Analizadas

| Ciudad | País | Hemisferio | Latitud | Longitud |
|--------|------|------------|---------|----------|
| 🇲🇽 Mexico City | México | Norte | 19.43° | -99.13° |
| 🇺🇸 New York | USA | Norte | 40.71° | -74.01° |
| 🇬🇧 London | Reino Unido | Norte | 51.51° | -0.13° |
| 🇯🇵 Tokyo | Japón | Norte | 35.68° | 139.65° |
| 🇦🇺 Sydney | Australia | Sur | -33.87° | 151.21° |
| 🇮🇳 Mumbai | India | Norte | 19.08° | 72.88° |
| 🇪🇬 Cairo | Egipto | Norte | 30.04° | 31.24° |
| 🇧🇷 São Paulo | Brasil | Sur | -23.55° | -46.63° |
| 🇩🇪 Berlin | Alemania | Norte | 52.52° | 13.41° |
| 🇨🇦 Toronto | Canadá | Norte | 43.65° | -79.38° |

---

## Metodología CRISP-DM

Este proyecto sigue rigurosamente el marco de trabajo CRISP-DM (Cross-Industry Standard Process for Data Mining):

### Comprensión del Negocio
- **Problema:** Necesidad de comprender patrones climáticos globales
- **Objetivo:** Identificar ciudades con mayor variabilidad térmica y tendencias de calentamiento
- **Métricas de éxito:** Análisis completo de 10 ciudades con 5 años de datos históricos

### Comprensión de los Datos
- **Fuentes:** 
  - API de OpenWeatherMap (datos actuales en JSON)
  - Datos históricos simulados (CSV)
  - Base de datos PostgreSQL (almacenamiento estructurado)
- **Volumen:** 600 registros mensuales (10 ciudades × 60 meses)
- **Calidad:** Datos validados y consistentes

### Preparación de los Datos (ETL)
```
EXTRACT → TRANSFORM → LOAD
   ↓           ↓          ↓
  API       Limpieza   PostgreSQL
  CSV       Validación    
```

### Modelado y Análisis
- Series de tiempo
- Análisis estacional
- Detección de tendencias
- Análisis de variabilidad

### Evaluación
- Validación estadística
- Identificación de patrones
- Generación de insights accionables

### Despliegue
- Documentación completa
- Código reproducible
- Publicación de resultados

---

## Arquitectura del Sistema

```
┌─────────────────┐
│   Fuentes de    │
│     Datos       │
├─────────────────┤
│ • OpenWeather   │
│   API (JSON)    │
│ • Datos CSV     │
│   Históricos    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  ETL Pipeline   │
├─────────────────┤
│ • Extract       │
│ • Transform     │
│ • Validate      │
│ • Load          │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   PostgreSQL    │
│    Database     │
├─────────────────┤
│ • cities        │
│ • temperatures  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Análisis EDA   │
├─────────────────┤
│ • Pandas        │
│ • Matplotlib    │
│ • Seaborn       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Resultados    │
├─────────────────┤
│ • Visualizaciones│
│ • Estadísticas  │
│ • Insights      │
└─────────────────┘
```

---

## Instalación

### Prerrequisitos

- Python 3.13+
- PostgreSQL 16+
- Git

### Paso 1: Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/temperatura-global.git
cd temperatura-global
```

### Paso 2: Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar PostgreSQL

```bash
# Conectarse a PostgreSQL
psql -U postgres

# Crear base de datos
CREATE DATABASE climate_db;
\q
```

### Paso 5: Configurar variables de entorno

Crear archivo `.env` en la raíz del proyecto:

```env
DB_HOST=localhost
DB_NAME=climate_db
DB_USER=postgres
DB_PASSWORD=tu_password
DB_PORT=5432
OPENWEATHER_API_KEY=tu_api_key_opcional
```

### Paso 6: Ejecutar ETL

```bash
python etl_temperature.py
```

### Paso 7: Ejecutar análisis

```bash
jupyter notebook
# Abrir: notebooks/01_analisis_exploratorio.ipynb
# Ejecutar todas las celdas
```

---

##  Estructura del Proyecto

```
proyecto-temperatura/
│
├──  README.md                          # Este archivo
├──  requirements.txt                   # Dependencias del proyecto
├──  .env                              # Configuración (no incluido en git)
├──  .gitignore                        # Archivos ignorados por git
├──  LICENSE                           # Licencia MIT
│
├──  etl_temperature.py                # Pipeline ETL principal
│
├──  notebooks/                        # Jupyter notebooks
│   └── 01_analisis_exploratorio.ipynb   # Análisis EDA completo
│
├──  data/                             # Datos generados
│   └── historical_temperatures.csv      # Backup de datos históricos
│
├──  resultados/                       # Resultados del análisis
│   ├── estadisticas_por_ciudad.csv      # Estadísticas descriptivas
│   └── hallazgos_principales.csv        # Resumen de hallazgos
│
├──  docs/                             # Documentación adicional
│   ├── arquitectura.md                  # Documentación técnica
│   └── metodologia.md                   # Detalles de metodología
│
└──  sql/                              # Scripts SQL
    └── schema.sql                       # Esquema de base de datos
```

---

##  Uso

### Ejecutar ETL completo

```bash
python etl_temperature.py
```

**Salida esperada:**
```
 PIPELINE ETL - ANÁLISIS DE TEMPERATURA GLOBAL
 Conexión exitosa!
 Esquema de base de datos creado
 Generados 600 registros (10 ciudades × 60 meses)
 600 registros históricos cargados exitosamente
 PIPELINE ETL COMPLETADO EXITOSAMENTE
```

### Consultar datos en PostgreSQL

```sql
-- Conectarse a la base de datos
psql -U postgres -d climate_db

-- Ver estadísticas por ciudad
SELECT 
    c.name,
    COUNT(*) as registros,
    ROUND(AVG(t.temp_avg)::numeric, 2) as temp_promedio,
    ROUND(MAX(t.temp_max)::numeric, 2) as temp_maxima,
    ROUND(MIN(t.temp_min)::numeric, 2) as temp_minima
FROM temperatures t
JOIN cities c ON t.city_id = c.id
GROUP BY c.name
ORDER BY temp_promedio DESC;
```

### Ejecutar análisis exploratorio

```bash
jupyter notebook notebooks/01_analisis_exploratorio.ipynb
```

---

##  Resultados y Hallazgos

### Hallazgos Principales

####  1. Ciudad Más Cálida
- **Mumbai, India**: 27.0°C promedio
- Menor variabilidad estacional (clima tropical)

####  2. Ciudad Más Fría
- **Toronto, Canadá**: 9.0°C promedio
- Mayor variabilidad estacional (clima continental)

####  3. Mayor Variabilidad Térmica
- **Toronto**: σ = 12.5°C
- Diferencia de hasta 40°C entre verano e invierno

####  4. Temperaturas Extremas
- **Máxima registrada**: 38.5°C en Cairo
- **Mínima registrada**: -15.2°C en Toronto

####  5. Tendencia de Calentamiento
- **Cambio promedio**: +0.035°C por año
- **Cambio total (2019-2023)**: +0.14°C

####  6. Patrón Hemisférico
- Hemisferio Norte: Verano en junio-agosto
- Hemisferio Sur: Verano en diciembre-febrero
- Patrones estacionales opuestos claramente identificados

### Visualizaciones Generadas

1.  Serie de tiempo de todas las ciudades
2.  Comparación de temperaturas promedio
3.  Boxplot de variabilidad
4.  Heatmap de patrones estacionales
5.  Análisis por hemisferio
6.  Tendencias de calentamiento
7.  Análisis de temperaturas extremas

---

##  Tecnologías Utilizadas

### Lenguajes y Frameworks
- **Python 3.13**: Lenguaje principal
- **SQL**: Consultas a base de datos

### Base de Datos
- **PostgreSQL 18.1**: Almacenamiento relacional
- **psycopg2**: Conector Python-PostgreSQL

### Análisis y Visualización
- **Pandas 2.2+**: Manipulación de datos
- **NumPy 1.26+**: Cálculos numéricos
- **Matplotlib 3.8+**: Visualizaciones estáticas
- **Seaborn 0.13+**: Visualizaciones estadísticas

### Herramientas de Desarrollo
- **Jupyter Notebook**: Análisis interactivo
- **python-dotenv**: Gestión de variables de entorno
- **Git**: Control de versiones

### APIs Externas
- **OpenWeatherMap API**: Datos meteorológicos actuales


---
##  Referencias

1. Chapman, P., et al. (2000). CRISP-DM 1.0 Step-by-step data mining guide.
2. McKinney, W. (2022). Python for Data Analysis, 3rd Edition. O'Reilly Media.
3. OpenWeatherMap API Documentation: https://openweathermap.org/api


