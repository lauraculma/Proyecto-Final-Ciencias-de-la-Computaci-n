# Coloreado de Grafos para Optimización de Frecuencias

## Descripción General

El sistema utiliza algoritmos de coloreado de grafos para optimizar la asignación de frecuencias de servicio en la red de transporte público de Bogotá, reduciendo conflictos operativos y maximizando la eficiencia en el uso de infraestructuras compartidas.

## Modelo de Grafo

### Representación

El grafo de conflictos operativos se define como **G = (V, E)** donde:

- **Vértices (V)**: Cada vértice representa una **ruta completa** de transporte (Metro, TransMilenio o SITP)
  - Ejemplo: Ruta M1 (Metro Línea 1), Ruta TM-A (TransMilenio Autopista Norte), Ruta SITP-123

- **Aristas (E)**: Una arista conecta dos rutas si existe un **conflicto operativo** entre ellas

### Criterios de Conflicto Operativo

Dos rutas **R₁** y **R₂** tienen un conflicto operativo (están conectadas por una arista) si cumplen cualquiera de las siguientes condiciones:

#### 1. **Compartición de Estaciones**
Cuando ambas rutas pasan por una o más estaciones comunes:
- Las rutas compiten por el uso del andén
- Pueden generar congestión en los puntos de transferencia
- Requieren coordinación temporal para evitar saturación

**Ejemplo**: Si la ruta Metro Línea 1 y TransMilenio Calle 26 comparten la estación "Av. Caracas", existe un conflicto.

#### 2. **Compartición de Corredores o Tramos de Vía**
Cuando dos rutas utilizan el mismo corredor físico o tramo de infraestructura:
- Corredores exclusivos de TransMilenio
- Segmentos de vía compartidos en sistemas BRT
- Tramos de vía férrea en el Metro

**Ejemplo**: Dos rutas de TransMilenio que circulan por la Autopista Norte en el mismo sentido tienen conflicto por uso del carril exclusivo.

#### 3. **Requerimiento de Infraestructura Compartida**
Cuando las rutas necesitan utilizar recursos limitados en el mismo intervalo temporal:
- Terminales de integración
- Patios de maniobras
- Sistemas de control de tráfico
- Personal operativo en puntos críticos

**Ejemplo**: Rutas que terminan en el mismo portal y requieren acceso al patio de buses simultáneamente.

## Algoritmo de Coloreado

### Objetivo

Asignar a cada ruta un **color** (representando un slot de frecuencia u horario de operación) tal que:

1. **Restricción de no adyacencia**: Dos rutas conectadas por una arista (con conflicto) NO pueden tener el mismo color
2. **Minimización cromática**: Se busca usar el mínimo número de colores posible
3. **Optimización de recursos**: Maximizar el número de rutas operando simultáneamente sin conflictos

### Interpretación de Colores

Cada **color** representa un **slot de operación** o **franja de frecuencia**:

- **Color 0**: Primer slot temporal (ej: minuto 0-15 de cada hora)
- **Color 1**: Segundo slot temporal (ej: minuto 15-30 de cada hora)
- **Color k**: k-ésimo slot temporal

**Rutas con el mismo color**: Pueden operar **simultáneamente** sin generar conflictos, maximizando la eficiencia operativa.

**Rutas con diferentes colores**: Deben operar en **slots temporales diferentes** para evitar conflictos.

### Algoritmos Implementados

El sistema implementa dos algoritmos de coloreado y selecciona el que produzca mejor resultado:

#### 1. **DSATUR (Degree of Saturation)**
- Algoritmo heurístico que selecciona vértices basándose en su grado de saturación
- Prioriza colorear primero los nodos más "difíciles" (con más vecinos ya coloreados)
- Eficiente para grafos con alta conectividad

#### 2. **Welsh-Powell**
- Ordena los vértices por grado descendente
- Asigna colores secuencialmente a rutas en orden de importancia (mayor número de conexiones)
- Efectivo para grafos con distribución heterogénea de grados

El sistema ejecuta ambos algoritmos y selecciona el que minimice el **número cromático** (mínimo de colores necesarios).

## Beneficios Operativos

### 1. **Reducción de Conflictos**
- Previene que rutas incompatibles operen simultáneamente
- Elimina cuellos de botella en estaciones compartidas
- Reduce congestión en corredores exclusivos

### 2. **Optimización de Recursos**
- Maximiza el número de rutas operando en paralelo
- Aprovecha al máximo la capacidad de infraestructura
- Distribuye la carga temporal de manera eficiente

### 3. **Mejora de Frecuencias**
- Permite asignar frecuencias más altas sin generar conflictos
- Facilita la coordinación entre diferentes sistemas de transporte
- Mejora los tiempos de espera para usuarios

### 4. **Eficiencia en Transferencias**
- Coordina llegadas de rutas complementarias
- Reduce tiempos muertos en estaciones de integración
- Optimiza flujos de pasajeros en puntos de transferencia

## Resultado del Sistema

Para una hora de operación específica (ej: hora pico de la mañana), el sistema genera:

1. **Número mínimo de slots**: Cantidad de franjas temporales necesarias (número cromático)
2. **Asignación de rutas**: Qué rutas operan en cada slot
3. **Métricas de eficiencia**: 
   - Rutas por slot (promedio)
   - Conflictos evitados
   - Utilización de infraestructura

### Ejemplo de Salida

```
Hora analizada: 8:00 AM (hora pico)
Algoritmo usado: DSATUR
Slots necesarios: 4
Total de rutas: 15
Eficiencia: 3.8 rutas por slot

SLOT 0:
  • Metro Línea 1: Portal El Dorado - Soacha
  • TransMilenio Calle 80
  • SITP Ruta 123

SLOT 1:
  • TransMilenio Autopista Norte
  • TransMilenio Calle 26
  • SITP Ruta 456

[... slots adicionales ...]
```

## Adaptabilidad del Sistema

El modelo es flexible y permite:

- Ajustar criterios de conflicto según necesidades operativas
- Incorporar nuevas rutas dinámicamente
- Modificar frecuencias según demanda horaria
- Integrar restricciones adicionales (mantenimiento, eventos especiales)

## Conclusión

El uso de coloreado de grafos para la asignación de frecuencias permite gestionar de manera óptima y científicamente fundamentada la operación de múltiples rutas de transporte que comparten infraestructura, maximizando la eficiencia del sistema mientras se minimizan los conflictos operativos.
