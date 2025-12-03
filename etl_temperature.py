"""
ETL para Análisis de Temperatura Global
Versión mejorada con variables de entorno

Ejecutar desde terminal:
    python etl_temperature.py
"""

import pandas as pd
import requests
import psycopg2
from psycopg2 import sql
from datetime import datetime, timedelta
import numpy as np
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# ============================================
# CONFIGURACIÓN DESDE .ENV
# ============================================

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'climate_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', ''),
    'port': int(os.getenv('DB_PORT', 5432))
}

OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')

# Ciudades a analizar
CITIES = [
    {'name': 'Mexico City', 'country': 'MX', 'lat': 19.4326, 'lon': -99.1332},
    {'name': 'New York', 'country': 'US', 'lat': 40.7128, 'lon': -74.0060},
    {'name': 'London', 'country': 'GB', 'lat': 51.5074, 'lon': -0.1278},
    {'name': 'Tokyo', 'country': 'JP', 'lat': 35.6762, 'lon': 139.6503},
    {'name': 'Sydney', 'country': 'AU', 'lat': -33.8688, 'lon': 151.2093},
    {'name': 'Mumbai', 'country': 'IN', 'lat': 19.0760, 'lon': 72.8777},
    {'name': 'Cairo', 'country': 'EG', 'lat': 30.0444, 'lon': 31.2357},
    {'name': 'Sao Paulo', 'country': 'BR', 'lat': -23.5505, 'lon': -46.6333},
    {'name': 'Berlin', 'country': 'DE', 'lat': 52.5200, 'lon': 13.4050},
    {'name': 'Toronto', 'country': 'CA', 'lat': 43.6532, 'lon': -79.3832}
]


# ============================================
# FUNCIONES DE UTILIDAD
# ============================================

def test_database_connection():
    """Prueba la conexión a la base de datos"""
    try:
        print("🔌 Probando conexión a PostgreSQL...")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute('SELECT version();')
        version = cursor.fetchone()
        print(f"✅ Conexión exitosa!")
        print(f"   PostgreSQL version: {version[0][:50]}...")
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        print("\n💡 Verifica:")
        print("   1. PostgreSQL está corriendo")
        print("   2. Las credenciales en .env son correctas")
        print("   3. La base de datos 'climate_db' existe")
        return False


def create_database_schema():
    """Crea las tablas necesarias en PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print("📝 Creando tablas...")
        
        # Tabla de ciudades
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cities (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                country VARCHAR(2) NOT NULL,
                latitude FLOAT NOT NULL,
                longitude FLOAT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(name, country)
            );
        """)
        
        # Tabla de temperaturas históricas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS temperatures (
                id SERIAL PRIMARY KEY,
                city_id INTEGER REFERENCES cities(id) ON DELETE CASCADE,
                date DATE NOT NULL,
                temp_avg FLOAT,
                temp_max FLOAT,
                temp_min FLOAT,
                source VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(city_id, date, source)
            );
        """)
        
        # Índices para mejorar consultas
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_temperatures_date 
            ON temperatures(date);
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_temperatures_city_date 
            ON temperatures(city_id, date);
        """)
        
        conn.commit()
        print("✅ Esquema de base de datos creado")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creando esquema: {e}")
        return False


# ============================================
# EXTRACT
# ============================================

def generate_historical_data():
    """Genera datos históricos simulados de 5 años"""
    print("\n📊 Generando datos históricos (2019-2024)...")
    
    data = []
    start_date = datetime(2019, 1, 1)
    
    # Temperaturas base por ciudad (promedio anual)
    temp_base = {
        'Mexico City': 17, 'New York': 12, 'London': 11,
        'Tokyo': 16, 'Sydney': 18, 'Mumbai': 27,
        'Cairo': 22, 'Sao Paulo': 19, 'Berlin': 10, 'Toronto': 9
    }
    
    for city in CITIES:
        base_temp = temp_base[city['name']]
        
        # 60 meses de datos (5 años)
        for month_offset in range(60):
            date = start_date + timedelta(days=30 * month_offset)
            month = date.month
            
            # Variación estacional
            if city['lat'] > 0:  # Hemisferio norte
                seasonal = 10 * np.sin((month - 4) * np.pi / 6)
            else:  # Hemisferio sur
                seasonal = 10 * np.sin((month - 10) * np.pi / 6)
            
            # Tendencia de calentamiento
            warming_trend = 0.02 * (month_offset / 12)
            
            # Ruido aleatorio
            noise = np.random.normal(0, 2)
            
            temp_avg = base_temp + seasonal + warming_trend + noise
            
            data.append({
                'city_name': city['name'],
                'country': city['country'],
                'date': date.date(),
                'temp_avg': round(temp_avg, 2),
                'temp_max': round(temp_avg + np.random.uniform(3, 7), 2),
                'temp_min': round(temp_avg - np.random.uniform(3, 7), 2)
            })
    
    df = pd.DataFrame(data)
    print(f"✅ Generados {len(df)} registros ({len(CITIES)} ciudades × 60 meses)")
    return df


# ============================================
# TRANSFORM
# ============================================

def transform_historical_data(df):
    """Limpia y valida datos históricos"""
    print("\n🔧 Transformando datos...")
    
    inicial = len(df)
    
    # Eliminar duplicados
    df = df.drop_duplicates(subset=['city_name', 'date'])
    
    # Eliminar nulos
    df = df.dropna()
    
    # Validar rangos de temperatura
    df = df[(df['temp_avg'] >= -50) & (df['temp_avg'] <= 60)]
    df = df[(df['temp_max'] >= -50) & (df['temp_max'] <= 60)]
    df = df[(df['temp_min'] >= -50) & (df['temp_min'] <= 60)]
    
    # Validar lógica de temperaturas
    df = df[df['temp_max'] > df['temp_avg']]
    df = df[df['temp_avg'] > df['temp_min']]
    
    # Ordenar
    df = df.sort_values(['city_name', 'date'])
    
    final = len(df)
    print(f"✅ Datos limpios: {final} registros válidos ({inicial - final} eliminados)")
    
    return df


# ============================================
# LOAD
# ============================================

def load_cities():
    """Carga ciudades a la base de datos"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        for city in CITIES:
            cursor.execute("""
                INSERT INTO cities (name, country, latitude, longitude)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (name, country) DO NOTHING;
            """, (city['name'], city['country'], city['lat'], city['lon']))
        
        conn.commit()
        print(f"✅ {len(CITIES)} ciudades cargadas")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error cargando ciudades: {e}")
        return False


def load_historical_temperatures(df):
    """Carga temperaturas históricas a PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        print(f"💾 Cargando {len(df)} registros históricos...")
        
        loaded = 0
        for _, row in df.iterrows():
            # Obtener city_id
            cursor.execute(
                "SELECT id FROM cities WHERE name = %s",
                (row['city_name'],)
            )
            result = cursor.fetchone()
            if not result:
                continue
                
            city_id = result[0]
            
            cursor.execute("""
                INSERT INTO temperatures (city_id, date, temp_avg, temp_max, temp_min, source)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (city_id, date, source) DO UPDATE
                SET temp_avg = EXCLUDED.temp_avg,
                    temp_max = EXCLUDED.temp_max,
                    temp_min = EXCLUDED.temp_min;
            """, (city_id, row['date'], row['temp_avg'], 
                  row['temp_max'], row['temp_min'], 'historical'))
            
            loaded += 1
            
            # Mostrar progreso cada 100 registros
            if loaded % 100 == 0:
                print(f"   Progreso: {loaded}/{len(df)} registros...")
        
        conn.commit()
        print(f"✅ {loaded} registros históricos cargados exitosamente")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error cargando temperaturas: {e}")
        return False


def get_database_stats():
    """Muestra estadísticas de la base de datos"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Contar registros por tabla
        cursor.execute("SELECT COUNT(*) FROM cities;")
        cities_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM temperatures;")
        temps_count = cursor.fetchone()[0]
        
        # Rango de fechas
        cursor.execute("""
            SELECT MIN(date), MAX(date) 
            FROM temperatures;
        """)
        date_range = cursor.fetchone()
        
        print("\n" + "="*60)
        print("📊 ESTADÍSTICAS DE LA BASE DE DATOS")
        print("="*60)
        print(f"🏙️  Ciudades: {cities_count}")
        print(f"🌡️  Registros de temperatura: {temps_count}")
        print(f"📅 Rango de fechas: {date_range[0]} a {date_range[1]}")
        print("="*60)
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error obteniendo estadísticas: {e}")


# ============================================
# PIPELINE PRINCIPAL
# ============================================

def run_etl_pipeline():
    """Ejecuta el pipeline completo de ETL"""
    
    print("\n" + "="*60)
    print("🚀 PIPELINE ETL - ANÁLISIS DE TEMPERATURA GLOBAL")
    print("="*60)
    
    # Paso 0: Verificar conexión
    if not test_database_connection():
        return False
    
    # Paso 1: Crear esquema
    print("\n" + "─"*60)
    print("PASO 1: Creando esquema de base de datos")
    print("─"*60)
    if not create_database_schema():
        return False
    
    # Paso 2: Extract
    print("\n" + "─"*60)
    print("PASO 2: EXTRACT - Extrayendo datos")
    print("─"*60)
    df_historical = generate_historical_data()
    
    # Paso 3: Transform
    print("\n" + "─"*60)
    print("PASO 3: TRANSFORM - Transformando datos")
    print("─"*60)
    df_clean = transform_historical_data(df_historical)
    
    # Paso 4: Load
    print("\n" + "─"*60)
    print("PASO 4: LOAD - Cargando a PostgreSQL")
    print("─"*60)
    
    if not load_cities():
        return False
    
    if not load_historical_temperatures(df_clean):
        return False
    
    # Guardar CSV de respaldo
    print("\n💾 Guardando CSV de respaldo...")
    os.makedirs('data', exist_ok=True)
    df_clean.to_csv('data/historical_temperatures.csv', index=False)
    print("✅ Archivo guardado: data/historical_temperatures.csv")
    
    # Mostrar estadísticas
    get_database_stats()
    
    print("\n✅ PIPELINE ETL COMPLETADO EXITOSAMENTE\n")
    print("🎯 Próximo paso: Análisis exploratorio con Jupyter")
    print("   Ejecuta: jupyter notebook\n")
    
    return True


# ============================================
# EJECUCIÓN
# ============================================

if __name__ == "__main__":
    success = run_etl_pipeline()
    
    if not success:
        print("\n⚠️  El pipeline no se completó correctamente")
        print("Revisa los mensajes de error arriba")
    
    exit(0 if success else 1)
