"""
Ejemplo de uso personalizado del Modelo del Estado Critico
Muestra como modificar parametros y generar visualizaciones especificas
"""

from critical_state_3d import CriticalStateModel, create_3d_visualization, create_animated_stress_path
from parametros_arcillas import get_parametros

# ============================================================================
# EJEMPLO 1: Usar parametros de una arcilla especifica
# ============================================================================

print("\n" + "="*70)
print("EJEMPLO 1: Visualizacion para Arcilla de Londres")
print("="*70 + "\n")

# Obtener parametros de arcilla de Londres
params = get_parametros('london_clay')
print(f"Usando parametros de: {params['descripcion']}")

# Crear modelo
model_london = CriticalStateModel(
    lambda_param=params['lambda_param'],
    kappa=params['kappa'],
    M=params['M'],
    gamma=params['gamma']
)

# Generar visualizacion
fig = create_3d_visualization(model_london)
fig.write_html('london_clay_3d.html')
print("Archivo generado: london_clay_3d.html\n")


# ============================================================================
# EJEMPLO 2: Crear animacion con OCR personalizado
# ============================================================================

print("="*70)
print("EJEMPLO 2: Animacion con OCR=8 (muy sobreconsolidada)")
print("="*70 + "\n")

# Usar parametros tipicos
model = CriticalStateModel(lambda_param=0.20, kappa=0.04, M=1.0, gamma=2.7)

# Crear animacion para arcilla muy sobreconsolidada
fig_anim = create_animated_stress_path(model, OCR=8, p0_prime=50)
fig_anim.write_html('animacion_OCR8.html')
print("Archivo generado: animacion_OCR8.html")
print("Esta animacion muestra el comportamiento de arcilla muy sobreconsolidada\n")


# ============================================================================
# EJEMPLO 3: Generar datos numericos de trayectorias
# ============================================================================

print("="*70)
print("EJEMPLO 3: Extraer datos numericos de trayectorias")
print("="*70 + "\n")

# Generar trayectoria para OCR=4
OCR = 4
p_path, q_path, v_path = model.generate_stress_path(OCR=OCR, p0_prime=100)

# Convertir a relacion de vacios
e_path = model.v_to_e(v_path)

# Mostrar algunos datos
print(f"Trayectoria para OCR = {OCR}:")
print(f"  Numero de puntos: {len(p_path)}")
print(f"\n  Primeros 5 puntos:")
print(f"  {'p\' (kPa)':<12} {'q (kPa)':<12} {'v':<12} {'e':<12}")
print("  " + "-"*50)
for i in range(min(5, len(p_path))):
    print(f"  {p_path[i]:<12.2f} {q_path[i]:<12.2f} {v_path[i]:<12.4f} {e_path[i]:<12.4f}")

print(f"\n  Estado final:")
print(f"  {p_path[-1]:<12.2f} {q_path[-1]:<12.2f} {v_path[-1]:<12.4f} {e_path[-1]:<12.4f}")


# ============================================================================
# EJEMPLO 4: Comparar diferentes arcillas
# ============================================================================

print("\n" + "="*70)
print("EJEMPLO 4: Comparacion de diferentes tipos de arcillas")
print("="*70 + "\n")

import plotly.graph_objects as go

# Crear figura
fig_comp = go.Figure()

# Seleccionar arcillas para comparar
arcillas_comparar = ['kaolin', 'london_clay', 'remolded_clay', 'bentonite']
colores = ['blue', 'red', 'green', 'purple']

for arcilla_nombre, color in zip(arcillas_comparar, colores):
    params = get_parametros(arcilla_nombre)

    model_temp = CriticalStateModel(
        lambda_param=params['lambda_param'],
        kappa=params['kappa'],
        M=params['M'],
        gamma=params['gamma']
    )

    # Generar trayectoria
    p, q, v = model_temp.generate_stress_path(OCR=2, p0_prime=100)

    fig_comp.add_trace(go.Scatter3d(
        x=p, y=q, z=v,
        mode='lines+markers',
        name=arcilla_nombre,
        line=dict(color=color, width=4),
        marker=dict(size=3)
    ))

# Configurar figura
fig_comp.update_layout(
    title='Comparacion de Trayectorias: Diferentes Tipos de Arcillas (OCR=2)',
    scene=dict(
        xaxis_title="p' (kPa)",
        yaxis_title="q (kPa)",
        zaxis_title="v",
        camera=dict(eye=dict(x=1.5, y=1.5, z=1.3))
    ),
    width=1200,
    height=800
)

fig_comp.write_html('comparacion_arcillas.html')
print("Archivo generado: comparacion_arcillas.html")
print("Muestra como diferentes arcillas se comportan bajo las mismas condiciones\n")


# ============================================================================
# EJEMPLO 5: Visualizar efecto del OCR
# ============================================================================

print("="*70)
print("EJEMPLO 5: Efecto del OCR en la trayectoria de esfuerzos")
print("="*70 + "\n")

fig_ocr = go.Figure()

OCR_values = [1, 1.5, 2, 4, 8, 16]
colors = ['blue', 'cyan', 'green', 'yellow', 'orange', 'red']

model = CriticalStateModel(lambda_param=0.20, kappa=0.04, M=1.0, gamma=2.7)

for ocr, color in zip(OCR_values, colors):
    p, q, v = model.generate_stress_path(OCR=ocr, p0_prime=50)

    fig_ocr.add_trace(go.Scatter3d(
        x=p, y=q, z=v,
        mode='lines+markers',
        name=f'OCR={ocr}',
        line=dict(color=color, width=4),
        marker=dict(size=3)
    ))

# Agregar CSL
p_csl = range(10, 300, 5)
import numpy as np
p_csl = np.array(p_csl)
fig_ocr.add_trace(go.Scatter3d(
    x=p_csl,
    y=model.csl_q(p_csl),
    z=model.csl(p_csl),
    mode='lines',
    name='CSL',
    line=dict(color='black', width=6, dash='dash')
))

fig_ocr.update_layout(
    title='Efecto del OCR en Trayectorias de Esfuerzos',
    scene=dict(
        xaxis_title="p' (kPa)",
        yaxis_title="q (kPa)",
        zaxis_title="v",
        camera=dict(eye=dict(x=1.5, y=1.5, z=1.3))
    ),
    width=1200,
    height=800
)

fig_ocr.write_html('efecto_OCR.html')
print("Archivo generado: efecto_OCR.html")
print("Muestra como el OCR afecta el comportamiento de la arcilla\n")


print("="*70)
print("TODOS LOS EJEMPLOS COMPLETADOS")
print("="*70)
print("\nArchivos generados:")
print("  1. london_clay_3d.html        - Arcilla de Londres")
print("  2. animacion_OCR8.html        - Animacion OCR=8")
print("  3. comparacion_arcillas.html  - Comparacion de arcillas")
print("  4. efecto_OCR.html            - Efecto del OCR")
print("\nAbre los archivos HTML en tu navegador para visualizar.")
