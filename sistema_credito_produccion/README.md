# Sistema de Extracción de Solicitudes de Crédito

Sistema de procesamiento automatizado para extracción y normalización de datos de solicitudes de crédito usando Grok API (x.AI).

Optimizado para procesamiento de alto volumen (2000+ solicitudes).

---

## Descripción

Aplicación Flask que procesa archivos Excel con solicitudes de crédito, extrae información estructurada mediante Grok AI y genera archivos Excel normalizados con 95+ campos estandarizados.

### Características principales

- Procesamiento por lotes optimizado para 2000+ archivos
- Extracción de 95+ campos específicos
- Normalización automática de datos
- Detección y eliminación de duplicados
- Reintentos automáticos ante fallos
- Interfaz web profesional
- Generación de 2 archivos de salida: Bruto y Normalizado

---

## Requisitos del Sistema

### Software necesario

**Opción 1: Docker (Recomendado)**
- Docker 20.10+
- Docker Compose 2.0+

**Opción 2: Instalación local**
- Python 3.11+
- pip 23.0+

### Servicios externos

- Grok API Key de x.AI (https://console.x.ai/)

---

## Instalación

### Método 1: Docker (Recomendado para producción)

#### 1. Clonar o descargar el proyecto

```bash
cd sistema_credito_produccion
```

#### 2. Configurar variables de entorno

```bash
cp .env.example .env
```

Editar `.env` y agregar tu API Key:

```env
GROK_API_KEY=xai-your-actual-api-key-here
GROK_MODEL=grok-beta
MAX_CHARS_PER_BATCH=80000
FILES_PER_BATCH_DIVISOR=4
API_TIMEOUT=300
PORT=5001
DEBUG=False
```

#### 3. Construir y ejecutar

```bash
docker-compose up -d
```

#### 4. Verificar que está corriendo

```bash
docker-compose logs -f
```

#### 5. Acceder a la aplicación

```
http://localhost:5001
```

#### Comandos útiles de Docker

```bash
# Ver logs
docker-compose logs -f app

# Detener
docker-compose down

# Reiniciar
docker-compose restart

# Reconstruir después de cambios
docker-compose up -d --build
```

---

### Método 2: Instalación Local

#### 1. Crear entorno virtual

```bash
python -m venv venv
```

#### 2. Activar entorno virtual

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

#### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

#### 4. Configurar variables de entorno

**Linux/Mac:**
```bash
export GROK_API_KEY="xai-your-actual-api-key-here"
export GROK_MODEL="grok-beta"
export MAX_CHARS_PER_BATCH=80000
export FILES_PER_BATCH_DIVISOR=4
```

**Windows:**
```cmd
set GROK_API_KEY=xai-your-actual-api-key-here
set GROK_MODEL=grok-beta
set MAX_CHARS_PER_BATCH=80000
set FILES_PER_BATCH_DIVISOR=4
```

Alternativamente, crear archivo `.env` igual que en Docker.

#### 5. Ejecutar aplicación

```bash
python app.py
```

#### 6. Acceder a la aplicación

```
http://localhost:5001
```

---

## Configuración de Grok API

### Obtener API Key

1. Acceder a https://console.x.ai/
2. Iniciar sesión o crear cuenta
3. Ir a "API Keys"
4. Crear nueva clave con:
   - Nombre: `SolicitudCredito`
   - Permisos: `Todo`
   - TPM (Tokens por minuto): `50000` o más
   - RPM (Requests por minuto): `50` o más

### Límites recomendados según volumen

**Pruebas (< 100 solicitudes):**
- TPM: 10,000
- RPM: 10

**Producción ligera (100-500 solicitudes):**
- TPM: 50,000
- RPM: 50

**Producción pesada (500-2000 solicitudes):**
- TPM: 100,000
- RPM: 100

**Alto volumen (2000+ solicitudes):**
- TPM: 200,000+
- RPM: 200+

---

## Uso del Sistema

### Flujo de trabajo

#### Paso 1: Crear configuración

1. Acceder a la interfaz web
2. Ingresar rutas de carpetas con archivos Excel (una por línea)
3. Click en "Crear CSV de Configuración"
4. El sistema escanea y lista todos los archivos .xlsx encontrados

#### Paso 2: Procesar archivos

1. Click en "Iniciar Procesamiento"
2. El sistema:
   - Extrae texto de archivos Excel
   - Envía datos a Grok API
   - Normaliza información
   - Genera archivos de salida

#### Paso 3: Descargar resultados

1. Acceder a "Gestión de Archivos"
2. Descargar archivos generados:
   - `data_bruto_TIMESTAMP.xlsx`: Datos sin procesar
   - `data_normalizado_TIMESTAMP.xlsx`: Datos estructurados

---

## Estructura de Archivos de Salida

### Campos extraídos (95 campos)

Los archivos de salida contienen los siguientes campos estructurados:

```
GARANTE, CUPO, CUENTA, NOMBRE, OBSERVACION, RIESGO_TOTAL, BANCO, GARANTIA, 
EDAD, CALIFICACION, POR_VENCER, DOCUMENTADO, VENDEDOR, PROVEEDORES, IESS, 
SRI, COTIZACION, CIUDAD, VENCIDA, RUC, CI_GARANTE, CI_TITULAR, SCORE_TITULAR, 
CI_CONYUGUE, SCORE_GARANTE, CORREO, TELEFONO, FECHA_POR_VENCER, 
CANTIDAD_COMPRAS, TOTAL_ESTADO_CUENTA, RIESGO_TOTAL_ACTUAL, 
RIESGO_TOTAL_MAS_ALTO, FECHA_VENCIMIENTO, FECHA_COTIZACION, CLIENTE_DESDE, 
TOTAL_COMPRAS, CODIGO_UNICO, COTIZACION_DETALLE, CHP_COTIZACION, 
SCORE_GENERAL, COMENTARIO_CIERRE_CREDITO, CIERRE_CREDITO, FECHA_DECISION, 
NEGADO_POR, APROBADO_POR, OBSERVACION_CLIENTE, OBSERVACION_CREDITO, 
SUPER_COMPANIAS, COMENTARIO_PROVEEDOR, CUPO_PROVEEDOR, OBSERVACION_BANCARIA, 
FECHA_PAGO_PROVEEDOR, RIESGO_TOTAL_COTIZACION, TOTAL_COTIZACION, 
ANIO_PROVEEDOR, COPIA_PAGOS_PREDIALES, CHEQUE_PROTESTADO, 
FUNCION_JUDICIAL_TITULAR, FUNCION_JUDICIAL_CONYUGUE, FECHA_SCORE_CONYUGUE, 
COMENTARIO_CONYUGUE, SCORE_CONYUGUE, NOMBRE_CONYUGUE, ANIO_RUC, 
FECHA_FJ_TITULAR, COMENTARIO_TITULAR, FECHA_APERTURA_CUENTA, ESTADO_CIVIL, 
FECHA_NACIMIENTO, CODIGO_BISS_CLIENTE, CODIGO_BISS_VENDEDOR, CARPETA_COMPLETA, 
ESTADO_INFORME, NUMERO_FOLDER, FECHA_FJ_CONYUGUE, FIRMA_CON_CONYUGUE, 
FIRMA_CON, CON_CONYUGUE, TIPO_CUENTA, FECHA_IMPUESTO_PREDIAL, 
COMENTARIO_PREDIAL, IMPUESTO_PREDIAL, FECHA_INFORME, MATRICULA_VEHICULO, 
COMENTARIO_FJ_EMPRESA, FUNCION_JUDICIAL_EMPRESA, FECHA_CALIF_REP_LEGAL, 
RUC_EMPRESA, NOMBRE_REP_LEGAL, NOMBRE_EMPRESA, CONTRATO_PROV, 
FIRMA_GARANTIA_CON, NOMBRE_GARANTE, FUNCION_JUDICIAL_GENERAL
```

### Formato de datos

- **Fechas:** AAAA-MM-DD
- **Números:** Sin símbolos, solo dígitos y decimales
- **Texto:** Sin caracteres especiales innecesarios
- **Vacíos:** Celdas vacías para datos no disponibles

---

## Optimización para Alto Volumen

### Configuración recomendada para 2000+ archivos

```env
# .env
GROK_API_KEY=xai-your-key
MAX_CHARS_PER_BATCH=80000
FILES_PER_BATCH_DIVISOR=4
API_TIMEOUT=300
```

### Estrategias de procesamiento

**Procesamiento por lotes:**
- El sistema divide automáticamente archivos grandes en lotes
- Cada lote se procesa secuencialmente
- Reintentos automáticos ante fallos

**Manejo de límites de API:**
- Sistema de reintentos exponenciales
- Detección automática de rate limits
- Espera inteligente entre lotes

---

## Solución de Problemas

### Error: "GROK_API_KEY not set"

**Causa:** Variable de entorno no configurada

**Solución Docker:**
```bash
# Verificar .env
cat .env | grep GROK_API_KEY

# Reiniciar contenedor
docker-compose restart
```

**Solución Local:**
```bash
export GROK_API_KEY="xai-your-key"
```

### Error: "Rate limit exceeded"

**Causa:** Límites de TPM/RPM excedidos

**Solución:**
1. Aumentar límites en console.x.ai
2. Reducir MAX_CHARS_PER_BATCH en .env
3. Aumentar FILES_PER_BATCH_DIVISOR
4. Esperar y reintentar

### Error: "Timeout"

**Causa:** Archivos muy grandes o conexión lenta

**Solución:**
```env
API_TIMEOUT=600  # Aumentar timeout a 10 minutos
MAX_CHARS_PER_BATCH=50000  # Reducir tamaño de lotes
```

### Contenedor Docker no inicia

```bash
# Ver logs detallados
docker-compose logs -f app

# Verificar permisos de carpetas
chmod -R 755 uploads outputs temp

# Reconstruir imagen
docker-compose build --no-cache
docker-compose up -d
```

---

## Variables de Entorno

### Variables obligatorias

```env
GROK_API_KEY          # API Key de x.AI (obligatoria)
```

### Variables opcionales

```env
GROK_MODEL            # Modelo a usar (default: grok-beta)
MAX_CHARS_PER_BATCH   # Caracteres por lote (default: 80000)
FILES_PER_BATCH_DIVISOR  # Divisor de archivos (default: 4)
API_TIMEOUT           # Timeout en segundos (default: 300)
PORT                  # Puerto del servidor (default: 5001)
DEBUG                 # Modo debug (default: False)
HOST                  # Host del servidor (default: 0.0.0.0)
```

