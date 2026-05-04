# Documentación Técnica: FLP Plugin Extractor

## 1. El Formato .FLP
Los archivos de FL Studio son archivos binarios basados en **Eventos**. No son bases de datos relacionales ni XML; son flujos de datos donde cada byte puede indicar un cambio de parámetro, un nombre de plugin o una nota MIDI.

### Desafío del Mixer
En la estructura de FL Studio, el Mixer es una de las partes más complejas. A diferencia de los canales (Channel Rack) que son colecciones lineales, el Mixer contiene:
- 125 Inserts estándar.
- 1 Master track.
- 1 "Current" track.
Cada uno de estos tiene su propio árbol de eventos que contiene 10 slots de efectos.

## 2. Implementación de PyFLP
El script utiliza `pyflp`, una librería de ingeniería inversa que mapea estos eventos a objetos de Python. 

### Lógica de Extracción de Efectos
Para asegurar la captura de procesadores (compresores, EQs), el script implementa una iteración profunda:
- **Objeto `Insert`:** Representa una pista del mixer. Implementa el protocolo de iteración en PyFLP.
- **Objeto `Slot`:** Representa uno de los 10 espacios de efectos. 
- **Propiedad `Plugin`:** Es un objeto polimórfico. Para VSTs, el nombre se extrae del encabezado del plugin; para plugins nativos, se usa el nombre interno de FL Studio.

## 3. Manejo de Rutas Windows en WSL
El sistema detecta el patrón `^[a-zA-Z]:` para identificar rutas de Windows.
- **Transformación:** `C:\Foo\Bar` -> `/mnt/c/Foo/Bar`
- **Normalización:** Se reemplazan todas las barras invertidas `\` por barras normales `/` para compatibilidad con el sistema de archivos de Linux.

## 4. Consideraciones de Rendimiento
- **I/O Bound:** El script está limitado principalmente por la velocidad de lectura del disco (especialmente a través del sistema de archivos cruzado de WSL).
- **Consumo de Memoria:** Es bajo (~100MB-200MB) ya que procesamos un archivo a la vez y solo guardamos los nombres de los plugins en memoria.
- **Seguridad de Hilos:** Actualmente es monohilo para maximizar la compatibilidad con el motor de parsing de `pyflp`, que no siempre es thread-safe en versiones antiguas de Python.
