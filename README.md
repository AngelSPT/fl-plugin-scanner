# FL Studio Plugin Scanner (WSL)

Este proyecto es una herramienta de auditoría técnica diseñada para productores musicales y estudios que operan en un entorno mixto de Windows y Linux (WSL). Su función principal es realizar un escaneo recursivo de proyectos de FL Studio (`.flp`) para extraer y consolidar una lista precisa de todos los plugins utilizados, tanto instrumentos como procesadores de efectos.

## 🚀 Características
- **Traducción Automática de Rutas:** Permite pegar rutas de Windows directamente en la terminal de Linux/WSL.
- **Auditoría Completa:** Escanea tanto el Channel Rack (Generadores) como los 125+ canales del Mixer y sus slots de efectos.
- **Reportes Inteligentes:** Genera archivos JSON únicos con marca de tiempo para evitar sobreescritura.
- **Resiliencia:** Manejo de errores para ignorar archivos corruptos o plugins de terceros con metadatos inusuales.

## 🛠 Requisitos
- **Python 3.8+**
- **Dependencias:** `pyflp` (para el parsing binario) y `tqdm` (para la barra de progreso).

## 📖 Uso
1. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

2. Ejecuta el escaneo pasando una o varias rutas de Windows (usa comillas simples):
   ```bash
   python3 scanner.py 'C:\MisProyectos\Beats' 'D:\Libreria\FLPs'
   ```

3. El reporte se guardará como `plugins_report_YYYYMMDD_HHMMSS.json`.

## 🏗 Arquitectura del Sistema
El script opera bajo un flujo de **Pipeline de Procesamiento de Datos**:
1. **Discovery:** Escaneo recursivo del sistema de archivos usando `pathlib`.
2. **Translation:** Regex para mapear letras de unidad de Windows (`C:`, `D:`) a puntos de montaje de WSL (`/mnt/c`, `/mnt/d`).
3. **Extraction:** Uso de `PyFLP` para navegar por el árbol de eventos binarios del archivo `.flp`.
4. **Aggregation:** Estructura de diccionario en memoria para unificar plugins únicos y contar su frecuencia de uso.
