# Guía de Instalación - Sistema de Optimización de Transporte de Bogotá

## 📋 Requisitos Previos

Antes de instalar el sistema, asegúrate de tener:

1. **Python 3.8 o superior**
   - Verifica con: `python --version` o `py --version`
   - Descarga desde: https://www.python.org/downloads/

2. **PostgreSQL 12 o superior**
   - Descarga desde: https://www.postgresql.org/download/
   - Durante la instalación, anota la contraseña del usuario `postgres`

3. **pgAdmin 4** (opcional, para visualizar la base de datos)
   - Normalmente se instala junto con PostgreSQL

## 🚀 Instalación Paso a Paso

### 1. Descargar el Proyecto

Extrae el archivo ZIP del proyecto en una carpeta de tu computadora, por ejemplo:
```
C:\bogota_transport_optimizer
```

### 2. Crear la Base de Datos

Abre **pgAdmin 4** o usa la terminal de PostgreSQL:

1. Conéctate al servidor PostgreSQL
2. Crea una nueva base de datos llamada `bogota_transport`
3. Asegúrate de que esté usando UTF-8 encoding

**Opción A: Desde pgAdmin 4**
- Click derecho en "Databases" → "Create" → "Database"
- Nombre: `bogota_transport`
- Owner: `postgres`
- Click "Save"

**Opción B: Desde terminal SQL**
```sql
CREATE DATABASE bogota_transport
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    CONNECTION LIMIT = -1;
```

### 3. Configurar Variables de Entorno

1. En la carpeta del proyecto, encontrarás el archivo `.env`
2. Ábrelo con un editor de texto (Notepad, VSCode, etc.)
3. **IMPORTANTE:** Cambia la contraseña por la que configuraste en PostgreSQL:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bogota_transport
DB_USER=postgres
DB_PASSWORD=TU_CONTRASEÑA_AQUI  # ← CAMBIAR ESTO
```

### 4. Crear Entorno Virtual

Abre **PowerShell** o **CMD** en la carpeta del proyecto:

```powershell
# Navegar a la carpeta
cd C:\bogota_transport_optimizer

# Crear entorno virtual
python -m venv venv
# o si python no funciona:
py -m venv venv

# Activar entorno virtual (PowerShell)
.\venv\Scripts\Activate.ps1

# Si da error de permisos en PowerShell, ejecuta:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Luego vuelve a intentar activar:
.\venv\Scripts\Activate.ps1
```

Deberías ver `(venv)` al inicio de tu línea de comandos.

### 5. Instalar Dependencias

Con el entorno virtual activado:

```powershell
pip install -r requirements.txt
```

Esto instalará:
- SQLAlchemy (ORM para base de datos)
- psycopg2-binary (Driver de PostgreSQL)
- python-dotenv (Manejo de variables de entorno)

### 6. Poblar la Base de Datos

Ejecuta el script de inicialización de datos:

```powershell
py -m database.seed_data
```

Este script creará:
- 35 estaciones (15 Metro, 15 TransMilenio, 5 SITP)
- 3 rutas principales
- Conexiones entre estaciones
- Datos de flujo de pasajeros
- Horarios

**Salida esperada:**
```
Creando estaciones...
✓ 15 estaciones de Metro creadas
✓ 15 estaciones de TransMilenio creadas
✓ 5 estaciones de SITP creadas

Creando rutas...
✓ Ruta Metro Línea 1 creada

...

✓ Base de datos poblada exitosamente
  Total estaciones: 35
  Total rutas: 3
  Total conexiones: ~30
```

### 7. Verificar Instalación

Ejecuta los tests para verificar que todo funciona:

```powershell
py -m tests.test_algorithms
```

Deberías ver:
```
EJECUTANDO TESTS DEL SISTEMA
1. Test Graph...
   ✓ Graph OK
   ✓ PriorityQueue OK
...
✅ TODOS LOS TESTS PASARON
```

## ▶️ Ejecutar el Sistema

Con el entorno virtual activado:

```powershell
py main.py
```

Verás el menú principal con 8 opciones:

```
================================================================================
               SISTEMA DE OPTIMIZACIÓN DE TRANSPORTE PÚBLICO
                         Bogotá - Metro, TransMilenio, SITP
================================================================================

MENÚ PRINCIPAL
1. 📊 Analizar conectividad de la red
2. 🚇 Simular ruta de pasajeros (camino más corto)
3. 🚦 Analizar congestión (flujo máximo)
4. 🔗 Optimizar conexiones (MST)
5. ⏰ Planificar frecuencias (coloreado de grafos)
6. 💡 Sugerir nuevas conexiones
7. 🔄 Análisis completo del sistema
8. ❌ Salir
```

## 🔧 Solución de Problemas Comunes

### Error: "python no se reconoce"
**Solución:** Usa `py` en lugar de `python`
```powershell
py --version
py -m venv venv
```

### Error: "Cannot be loaded because running scripts is disabled"
**Solución:** Cambiar política de ejecución en PowerShell
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Error: "password authentication failed"
**Solución:** Verifica la contraseña en el archivo `.env`
- Abre `.env` y asegúrate de que `DB_PASSWORD` tenga tu contraseña correcta de PostgreSQL

### Error: "database does not exist"
**Solución:** Crea la base de datos en pgAdmin 4 o con SQL:
```sql
CREATE DATABASE bogota_transport;
```

### Error: "ModuleNotFoundError"
**Solución:** Asegúrate de tener el entorno virtual activado
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Error al ejecutar seed_data.py: "La tabla ya existe"
**Solución:** Si necesitas reiniciar la base de datos:
1. Abre pgAdmin 4
2. Click derecho en `bogota_transport` → "Query Tool"
3. Ejecuta:
```sql
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
```
4. Vuelve a ejecutar: `py -m database.seed_data`

## 📦 Compartir el Proyecto

Para compartir el proyecto con otros:

### Opción 1: Archivo ZIP (Recomendado)

1. **NO incluir la carpeta `venv`** (es muy pesada y se regenera)
2. Comprimir las siguientes carpetas y archivos:
   ```
   bogota_transport_optimizer/
   ├── algorithms/
   ├── config/
   ├── data_structures/
   ├── database/
   ├── optimization/
   ├── simulation/
   ├── tests/
   ├── .env
   ├── .gitignore
   ├── main.py
   ├── requirements.txt
   ├── README.md
   ├── INSTALACION.md
   └── (NO incluir venv/)
   ```

3. Crear archivo ZIP
4. Compartir por correo, Drive, OneDrive, etc.

### Opción 2: Repositorio Git

Si usas Git/GitHub:

```powershell
# Inicializar repositorio
git init

# Agregar archivos (venv está en .gitignore)
git add .

# Commit inicial
git commit -m "Sistema de optimización de transporte de Bogotá"

# Subir a GitHub (después de crear el repositorio en GitHub)
git remote add origin https://github.com/tu-usuario/bogota-transport.git
git push -u origin main
```

## 📝 Notas Importantes

1. **Archivo .env:** Cada persona debe configurar su propia contraseña
2. **Base de datos:** Cada persona debe crear la base de datos `bogota_transport` en su PostgreSQL local
3. **Entorno virtual:** Se crea localmente, no se comparte
4. **Python:** Verificar que tengan Python 3.8+ instalado

## 📞 Soporte

Si tus compañeros tienen problemas, pueden:
1. Revisar esta guía completa
2. Verificar la sección de "Solución de Problemas"
3. Revisar que todos los requisitos previos estén instalados
4. Verificar que la base de datos esté corriendo (`pgAdmin 4` → Servers → PostgreSQL)

## ✅ Checklist de Instalación

- [ ] Python 3.8+ instalado
- [ ] PostgreSQL 12+ instalado y corriendo
- [ ] Base de datos `bogota_transport` creada
- [ ] Archivo `.env` configurado con contraseña correcta
- [ ] Entorno virtual creado (`python -m venv venv`)
- [ ] Entorno virtual activado (`.\venv\Scripts\Activate.ps1`)
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Base de datos poblada (`py -m database.seed_data`)
- [ ] Tests pasando (`py -m tests.test_algorithms`)
- [ ] Sistema ejecutándose (`py main.py`)

¡Listo! 🎉
