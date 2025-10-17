# Visualización 3D del Modelo del Estado Crítico para Arcillas

Visualización interactiva en 3D del Modelo del Estado Crítico para arcillas, incluyendo superficies de Hvorslev y Roscoe, y trayectorias de esfuerzos para diferentes valores de OCR.

## Instalación

```bash
pip install -r requirements.txt
```

## Uso Rápido

```bash
python critical_state_3d.py
```

Esto generará 3 archivos HTML:
1. `modelo_estado_critico_3d.html` - Visualización completa en 3D
2. `animacion_trayectoria.html` - Animación de trayectoria de esfuerzos
3. `proyecciones_2d.html` - Proyecciones 2D tradicionales

## Parámetros del Modelo

### Parámetros por Defecto (valores típicos):

- **λ (lambda)**: 0.20 - Pendiente de la línea de compresión virgen (NCL)
- **κ (kappa)**: 0.04 - Pendiente de la línea de descarga/recarga (URL)
- **M**: 1.0 - Pendiente de la línea del estado crítico en espacio p'-q
- **Γ (gamma)**: 2.7 - Intercepto de CSL en v-ln(p') cuando p'=1 kPa

### Personalizar Parámetros

Edita el código en `critical_state_3d.py` (líneas 435-438):

```python
lambda_param = 0.20  # Modifica aquí
kappa = 0.04         # Modifica aquí
M = 1.0              # Modifica aquí
gamma = 2.7          # Modifica aquí
```

### Relación entre Variables:

- **v** (volumen específico) = 1 + **e** (relación de vacíos)
- **OCR** (Over-Consolidation Ratio) = p'c / p'0

## Características

### 1. Visualización 3D Completa
- Superficies de Roscoe (arcillas normalmente consolidadas)
- Superficies de Hvorslev (arcillas sobreconsolidadas)
- Línea del Estado Crítico (CSL) en 3D
- Trayectorias de esfuerzos para OCR = 1, 2, 4, 8
- **Interactiva**: Rotar, zoom, pan con el mouse

### 2. Animación de Trayectorias
- Muestra el proceso de carga paso a paso
- Visualiza cómo el material se aproxima al estado crítico
- Controles de Play/Pause

### 3. Proyecciones 2D
- Plano v - ln(p'): NCL, CSL, URLs
- Plano q - p': CSL y trayectorias de esfuerzos

## Personalización Avanzada

### Generar trayectorias personalizadas:

```python
from critical_state_3d import CriticalStateModel

# Crear modelo
model = CriticalStateModel(lambda_param=0.25, kappa=0.05, M=1.2, gamma=2.8)

# Generar trayectoria
OCR = 6
p0_prime = 100  # kPa
p_path, q_path, v_path = model.generate_stress_path(OCR=OCR, p0_prime=p0_prime)

# Convertir a relación de vacíos
e_path = model.v_to_e(v_path)
```

### Modificar OCR en la animación:

Edita la línea 482 en `critical_state_3d.py`:

```python
fig_anim = create_animated_stress_path(model, OCR=8, p0_prime=100)
```

## Conceptos del Modelo

### Líneas Principales:
- **NCL** (Normal Consolidation Line): v = Γ - λ·ln(p')
- **URL** (Unloading-Reloading Line): v = v₀ - κ·ln(p'/p'₀)
- **CSL** (Critical State Line): v = Γ - λ·ln(p'), q = M·p'

### Superficies:
- **Roscoe**: Para arcillas NC (OCR = 1)
- **Hvorslev**: Para arcillas OC (OCR > 1)

### Comportamiento según OCR:
- **OCR = 1**: Normalmente consolidado (comportamiento dúctil)
- **OCR > 1**: Sobreconsolidado (comportamiento más rígido/frágil)
- **OCR >> 1**: Muy sobreconsolidado (comportamiento casi elástico hasta yield)

## Ejes de la Visualización 3D

- **Eje X**: p' (kPa) - Esfuerzo medio efectivo = (σ'₁ + σ'₂ + σ'₃)/3
- **Eje Y**: q (kPa) - Esfuerzo desviador = σ'₁ - σ'₃
- **Eje Z**: v - Volumen específico = 1 + e

## Para Presentación

Los archivos HTML son completamente independientes y se pueden:
- Abrir en cualquier navegador
- Compartir por correo o USB
- Incrustar en presentaciones web
- Proyectar en clase directamente desde el navegador

**Tip**: Usa el modo pantalla completa del navegador (F11) para presentaciones.

## Requisitos del Sistema

- Python 3.8+
- Navegador web moderno (Chrome, Firefox, Edge)
- ~50 MB de RAM para visualizaciones

## Autor

Proyecto para curso de Comportamiento del Suelo (Posgrado)
