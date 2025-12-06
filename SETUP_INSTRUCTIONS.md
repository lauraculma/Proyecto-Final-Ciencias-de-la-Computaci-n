# 🚀 Guía de Instalación y Configuración Paso a Paso

## PASO 1: Preparar el Entorno

### 1.1 Verificar Python
Abre PowerShell y verifica que tienes Python 3.8 o superior:

```powershell
python --version
```

### 1.2 Crear y Activar Entorno Virtual
En PowerShell, navega a la carpeta del proyecto y ejecuta:

```powershell
cd C:\bogota_transport_optimizer
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Nota**: Si encuentras error de ejecución de scripts, ejecuta esto primero:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 1.3 Instalar Dependencias
Con el entorno virtual activado:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

---

## PASO 2: Configurar PostgreSQL

### 2.1 Instalar PostgreSQL
Si no tienes PostgreSQL instalado:
1. Descarga desde: https://www.postgresql.org/download/windows/
2. Instala con las opciones por defecto
3. Recuerda la contraseña que configures para el usuario `postgres`

### 2.2 Crear la Base de Datos
Abre **SQL Shell (psql)** o **pgAdmin** y ejecuta:

```sql
CREATE DATABASE bogota_transport;
```

O desde PowerShell:
```powershell
# Navega a la carpeta bin de PostgreSQL (ejemplo)
cd "C:\Program Files\PostgreSQL\16\bin"
.\createdb.exe -U postgres bogota_transport
```

### 2.3 Configurar Variables de Entorno
En la carpeta del proyecto, crea un archivo `.env` basado en `.env.example`:

```powershell
cd C:\bogota_transport_optimizer
Copy-Item .env.example .env
notepad .env
```

Edita el archivo `.env` con tus credenciales:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bogota_transport
DB_USER=postgres
DB_PASSWORD=TU_CONTRASEÑA_AQUI
DEBUG=True
LOG_LEVEL=INFO
```

**¡IMPORTANTE!** Cambia `TU_CONTRASEÑA_AQUI` por la contraseña que configuraste en PostgreSQL.

---

## PASO 3: Inicializar la Base de Datos

### 3.1 Verificar Conexión
Con el entorno virtual activado, prueba la conexión:

```powershell
python -c "from config.database import engine; print('Conexión exitosa!' if engine else 'Error')"
```

### 3.2 Crear Tablas y Poblar Datos
Ejecuta el script de inicialización:

```powershell
python database/seed_data.py
```

Este script:
- ✅ Crea todas las tablas necesarias
- ✅ Inserta estaciones del Metro (15 estaciones)
- ✅ Inserta estaciones de TransMilenio (15 estaciones)
- ✅ Inserta estaciones de SITP (5 estaciones)
- ✅ Crea conexiones entre estaciones
- ✅ Genera datos de flujo de pasajeros
- ✅ Crea horarios

**Deberías ver una salida como:**
```
==================================================
INICIANDO POBLACIÓN DE BASE DE DATOS
==================================================

1. Inicializando tablas...
✓ Base de datos inicializada correctamente

2. Creando estaciones y rutas del Metro...
✓ Creadas 15 estaciones del Metro Línea 1

3. Creando estaciones y rutas de TransMilenio...
✓ Creadas 15 estaciones de TransMilenio

...

==================================================
✓ BASE DE DATOS POBLADA EXITOSAMENTE
==================================================
```

### 3.3 Verificar los Datos (Opcional)
Puedes verificar que todo se creó correctamente:

**Opción A - Usando psql:**
```powershell
psql -U postgres -d bogota_transport
```

Luego en psql:
```sql
\dt  -- Ver todas las tablas
SELECT COUNT(*) FROM stations;  -- Debería mostrar 35 estaciones
SELECT COUNT(*) FROM routes;    -- Debería mostrar 3 rutas
SELECT COUNT(*) FROM connections;  -- Debería mostrar ~30 conexiones
\q  -- Salir
```

**Opción B - Usando pgAdmin:**
1. Abre pgAdmin
2. Conecta al servidor local
3. Navega a: Databases → bogota_transport → Schemas → public → Tables
4. Haz clic derecho en cualquier tabla → View/Edit Data → All Rows

---

## PASO 4: Verificar la Instalación

### 4.1 Test de Importaciones
Verifica que todos los módulos se pueden importar:

```powershell
python -c "from data_structures import Graph, PriorityQueue; print('✓ Módulos cargados correctamente')"
```

### 4.2 Test de Base de Datos
Verifica que puedes consultar la base de datos:

```powershell
python -c "from database.models import Station; from config.database import SessionLocal; db = SessionLocal(); print(f'✓ Total estaciones: {db.query(Station).count()}'); db.close()"
```

---

## ¿Problemas Comunes?

### Error: "No module named 'psycopg2'"
**Solución:**
```powershell
pip install psycopg2-binary
```

### Error: "could not connect to server"
**Solución:**
1. Verifica que PostgreSQL esté corriendo:
   - Abre "Servicios" de Windows
   - Busca "postgresql" y verifica que esté "En ejecución"
2. Verifica el puerto en `.env` (por defecto 5432)
3. Verifica usuario y contraseña

### Error: "ExecutionPolicy"
**Solución:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Error: "database does not exist"
**Solución:** Crea la base de datos manualmente:
```powershell
createdb -U postgres bogota_transport
```

---

## ¿Todo Funcionó? 🎉

Si completaste todos los pasos sin errores, **¡felicitaciones!** Ya tienes:

✅ Entorno virtual configurado  
✅ Dependencias instaladas  
✅ Base de datos PostgreSQL funcionando  
✅ Tablas creadas con datos de prueba  
✅ 35 estaciones de transporte  
✅ Múltiples rutas y conexiones  

---

## Siguiente Paso

Una vez que hayas completado esto, **avísame** y continuaremos con:

📍 **PASO SIGUIENTE**: Crear los algoritmos de caminos mínimos (Dijkstra, A*, Floyd-Warshall)

---

## Comandos Rápidos de Referencia

```powershell
# Activar entorno virtual
cd C:\bogota_transport_optimizer
.\venv\Scripts\Activate.ps1

# Desactivar entorno virtual
deactivate

# Reiniciar base de datos (CUIDADO: borra todo)
python -c "from config.database import drop_db; drop_db()"
python database/seed_data.py

# Ver tablas
psql -U postgres -d bogota_transport -c "\dt"

# Contar registros
psql -U postgres -d bogota_transport -c "SELECT 'Estaciones:', COUNT(*) FROM stations UNION ALL SELECT 'Rutas:', COUNT(*) FROM routes UNION ALL SELECT 'Conexiones:', COUNT(*) FROM connections;"
```

---

**¿Listo para empezar?** ¡Ejecuta los comandos del PASO 1! 🚀
