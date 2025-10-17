"""
Visualización 3D del Modelo del Estado Crítico para Arcillas
Incluye superficies de Hvorslev, Roscoe y trayectorias de esfuerzos
"""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px


class CriticalStateModel:
    """
    Modelo del Estado Crítico para arcillas

    Parámetros:
    -----------
    lambda_param : float
        Pendiente de la línea de compresión virgen (NCL) en espacio v-ln(p')
    kappa : float
        Pendiente de la línea de descarga/recarga (URL) en espacio v-ln(p')
    M : float
        Pendiente de la línea del estado crítico en espacio p'-q
    gamma : float
        Intercepto de CSL en v-ln(p') cuando p'=1 kPa
    """

    def __init__(self, lambda_param=0.20, kappa=0.04, M=1.0, gamma=2.7):
        self.lambda_param = lambda_param
        self.kappa = kappa
        self.M = M
        self.gamma = gamma

    def v_to_e(self, v):
        """Convierte volumen específico a relación de vacíos"""
        return v - 1

    def e_to_v(self, e):
        """Convierte relación de vacíos a volumen específico"""
        return e + 1

    def ncl(self, p_prime):
        """Línea de Compresión Normal (NCL): v = Γ - λ·ln(p')"""
        return self.gamma - self.lambda_param * np.log(p_prime)

    def url(self, p_prime, v0, p0):
        """Línea de Descarga/Recarga (URL): v = v0 - κ·ln(p'/p0)"""
        return v0 - self.kappa * np.log(p_prime / p0)

    def csl(self, p_prime):
        """Línea del Estado Crítico (CSL): v = Γ - λ·ln(p')"""
        return self.gamma - self.lambda_param * np.log(p_prime)

    def csl_q(self, p_prime):
        """Línea del Estado Crítico en espacio p'-q: q = M·p'"""
        return self.M * p_prime

    def state_boundary_surface(self, v_levels=None, n_points=50):
        """
        Genera la State Boundary Surface completa (superficie cerrada)
        Para diferentes niveles de v, crea elipses en el plano p'-q

        Ecuación: q² = M²·p'·(p_c - p')
        donde: p_c = exp((Γ - v)/λ)
        """
        if v_levels is None:
            # Generar diferentes niveles de v
            v_levels = np.linspace(1.8, 2.6, 15)

        p_all = []
        q_all = []
        v_all = []

        for v in v_levels:
            # Calcular p_c para este nivel de v
            # v = Γ - λ·ln(p_c) => p_c = exp((Γ - v)/λ)
            p_c = np.exp((self.gamma - v) / self.lambda_param)

            # Para este p_c, la superficie de yield en p'-q es una elipse
            # q² = M²·p'·(p_c - p')
            # El máximo de q ocurre en p' = p_c/2
            # q_max = M·p_c/2

            # Generar puntos en la elipse
            p_ellipse = np.linspace(0.01, p_c * 0.99, n_points)

            # Calcular q correspondiente (rama positiva de la elipse)
            q_ellipse = self.M * np.sqrt(p_ellipse * (p_c - p_ellipse))

            # Agregar ambos lados (q positivo y q=0)
            # Lado con q > 0
            p_all.extend(p_ellipse)
            q_all.extend(q_ellipse)
            v_all.extend([v] * len(p_ellipse))

            # Línea de cierre en q=0 (de vuelta al origen)
            p_return = np.linspace(p_ellipse[-1], p_ellipse[0], n_points//4)
            q_return = np.zeros_like(p_return)
            p_all.extend(p_return)
            q_all.extend(q_return)
            v_all.extend([v] * len(p_return))

        return np.array(p_all), np.array(q_all), np.array(v_all)

    def roscoe_surface(self, p_prime_range, q_range):
        """
        Lado de Roscoe de la superficie de yield (lado seco, NC)
        Para cada (p', q), calcula el v correspondiente
        Lado derecho de la CSL
        """
        p_prime, q = np.meshgrid(p_prime_range, q_range)

        # Para cada punto (p', q), calculamos p_c de la ecuación de yield
        # q² = M²·p'·(p_c - p')
        # Despejando: p_c = p' + q²/(M²·p')
        p_c = p_prime + (q**2) / (self.M**2 * p_prime + 1e-10)

        # Volumen específico: v = Γ - λ·ln(p_c)
        v = self.gamma - self.lambda_param * np.log(np.maximum(p_c, 0.1))

        # Filtrar: solo lado Roscoe (p' >= p' de CSL)
        p_cs = q / (self.M + 1e-10)  # p' en CSL para este q
        mask = (p_prime > 0) & (q >= 0) & (q <= self.M * p_prime) & (p_prime >= p_cs)
        v[~mask] = np.nan

        return p_prime, q, v

    def hvorslev_surface(self, p_prime_range, q_range):
        """
        Lado de Hvorslev de la superficie de yield (lado húmedo, OC)
        Lado izquierdo de la CSL
        """
        p_prime, q = np.meshgrid(p_prime_range, q_range)

        # Misma ecuación, diferente región
        p_c = p_prime + (q**2) / (self.M**2 * p_prime + 1e-10)
        v = self.gamma - self.lambda_param * np.log(np.maximum(p_c, 0.1))

        # Filtrar: solo lado Hvorslev (p' <= p' de CSL)
        p_cs = q / (self.M + 1e-10)
        mask = (p_prime > 0) & (q >= 0) & (q <= self.M * p_prime) & (p_prime <= p_cs) & (p_prime > 1)
        v[~mask] = np.nan

        return p_prime, q, v

    def generate_stress_path(self, OCR, p0_prime=100, num_points=100):
        """
        Genera una trayectoria de esfuerzos para un OCR dado

        Parámetros:
        -----------
        OCR : float
            Over-Consolidation Ratio
        p0_prime : float
            Esfuerzo medio efectivo inicial
        num_points : int
            Número de puntos en la trayectoria
        """

        # Calculamos p'_c (presión de preconsolidación)
        p_c = OCR * p0_prime

        # Estado inicial
        p_prime_init = p0_prime
        q_init = 0

        # Volumen específico inicial (en URL)
        v_c = self.ncl(p_c)  # Punto en NCL
        v_init = v_c - self.kappa * np.log(p_prime_init / p_c)

        # Trayectoria de carga drenada (p' aumenta, q aumenta)
        # Relación típica: dq/dp' = 3 para compresión triaxial
        eta = 3  # Relación de esfuerzos

        path_p = []
        path_q = []
        path_v = []

        # Fase 1: Carga hasta yield (si OCR > 1)
        if OCR > 1:
            # Carga elástica hasta p_c
            p_elastic = np.linspace(p_prime_init, p_c, num_points // 3)
            for p in p_elastic:
                q = eta * (p - p_prime_init)
                v = v_init - self.kappa * np.log(p / p_prime_init)
                path_p.append(p)
                path_q.append(q)
                path_v.append(v)
        else:
            # Si OCR = 1, comenzamos directamente en NCL
            path_p.append(p_prime_init)
            path_q.append(q_init)
            path_v.append(self.ncl(p_prime_init))

        # Fase 2: Carga plástica hasta CSL
        # En esta fase, el material yield y se acerca a la CSL
        p_current = path_p[-1]
        q_current = path_q[-1]
        v_current = path_v[-1]

        # Calculamos el punto de intersección con CSL
        # CSL: q = M·p'
        # Trayectoria: q = eta·(p' - p0) + q0
        # Intersección: M·p' = eta·(p' - p0) + q0
        p_csl = (eta * p_current - q_current) / (eta - self.M)

        if p_csl > p_current:
            p_plastic = np.linspace(p_current, p_csl, num_points // 2)
            for i, p in enumerate(p_plastic[1:]):
                # q sigue la trayectoria de carga
                q = q_current + eta * (p - p_current)

                # v disminuye según una transición de URL a NCL
                # Interpolación entre comportamiento elástico y plástico
                alpha = i / len(p_plastic)  # Factor de transición

                # Componente elástica
                v_elastic = v_current - self.kappa * np.log(p / p_current)

                # Componente plástica (hacia NCL)
                v_plastic = self.ncl(p)

                # Interpolación
                v = (1 - alpha) * v_elastic + alpha * v_plastic

                path_p.append(p)
                path_q.append(q)
                path_v.append(v)

        return np.array(path_p), np.array(path_q), np.array(path_v)


def create_3d_visualization(model, show_animation=True):
    """
    Crea visualización 3D interactiva del modelo del estado crítico
    """

    # Rangos para las superficies
    p_prime_range = np.linspace(10, 300, 50)
    q_range = np.linspace(0, 300, 50)

    # Crear figura
    fig = go.Figure()

    # 1. Línea del Estado Crítico (CSL) en 3D
    p_csl = np.linspace(10, 300, 100)
    q_csl = model.csl_q(p_csl)
    v_csl = model.csl(p_csl)

    fig.add_trace(go.Scatter3d(
        x=p_csl, y=q_csl, z=v_csl,
        mode='lines',
        name='CSL (Línea Estado Crítico)',
        line=dict(color='red', width=6),
        showlegend=True
    ))

    # 2. Línea de Compresión Normal (NCL) - en el plano q=0
    v_ncl = model.ncl(p_csl)
    fig.add_trace(go.Scatter3d(
        x=p_csl, y=np.zeros_like(p_csl), z=v_ncl,
        mode='lines',
        name='NCL (Compresión Virgen)',
        line=dict(color='blue', width=4, dash='dash'),
        showlegend=True
    ))

    # 2.5 State Boundary Surface completa (superficie cerrada)
    p_sbs, q_sbs, v_sbs = model.state_boundary_surface(v_levels=np.linspace(1.9, 2.5, 20), n_points=60)
    fig.add_trace(go.Scatter3d(
        x=p_sbs, y=q_sbs, z=v_sbs,
        mode='markers',
        marker=dict(size=2, color=v_sbs, colorscale='Viridis', opacity=0.7),
        name='State Boundary Surface',
        showlegend=True
    ))

    # 3. (Opcional) Superficie de Roscoe y Hvorslev por separado - comentado
    # Descomentar si se desea ver las mitades por separado
    # p_roscoe, q_roscoe, v_roscoe = model.roscoe_surface(p_prime_range, q_range)
    # fig.add_trace(go.Surface(
    #     x=p_roscoe, y=q_roscoe, z=v_roscoe,
    #     name='Superficie Roscoe (NC)',
    #     colorscale='Blues',
    #     opacity=0.6,
    #     showscale=False
    # ))

    # p_hvorslev, q_hvorslev, v_hvorslev = model.hvorslev_surface(
    #     p_prime_range, q_range
    # )
    # fig.add_trace(go.Surface(
    #     x=p_hvorslev, y=q_hvorslev, z=v_hvorslev,
    #     name='Superficie Hvorslev (OC)',
    #     colorscale='Reds',
    #     opacity=0.4,
    #     showscale=False
    # ))

    # 4. Trayectorias de esfuerzos para diferentes OCR
    OCR_values = [1, 2, 4, 8]
    colors = ['green', 'orange', 'purple', 'brown']

    for ocr, color in zip(OCR_values, colors):
        p_path, q_path, v_path = model.generate_stress_path(OCR=ocr, p0_prime=50)

        fig.add_trace(go.Scatter3d(
            x=p_path, y=q_path, z=v_path,
            mode='lines+markers',
            name=f'Trayectoria OCR={ocr}',
            line=dict(color=color, width=4),
            marker=dict(size=3),
            showlegend=True
        ))

    # Configuración de la figura
    fig.update_layout(
        title={
            'text': 'Modelo del Estado Crítico para Arcillas - Visualización 3D Interactiva',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16}
        },
        scene=dict(
            xaxis_title="p' (kPa) - Esfuerzo Medio Efectivo",
            yaxis_title="q (kPa) - Esfuerzo Desviador",
            zaxis_title="v - Volumen Específico",
            xaxis=dict(autorange=True),  # Izquierda a derecha (menor a mayor)
            yaxis=dict(autorange=True),  # Abajo a arriba (menor a mayor)
            zaxis=dict(autorange=True),  # Abajo a arriba (menor a mayor)
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.3)
            ),
            aspectmode='manual',
            aspectratio=dict(x=1, y=1, z=0.8)
        ),
        width=1200,
        height=800,
        showlegend=True,
        legend=dict(
            x=0.02,
            y=0.98,
            bgcolor='rgba(255, 255, 255, 0.8)'
        )
    )

    return fig


def create_animated_stress_path(model, OCR=4, p0_prime=50):
    """
    Crea una animación de una trayectoria de esfuerzos específica
    """

    # Generar trayectoria
    p_path, q_path, v_path = model.generate_stress_path(OCR=OCR, p0_prime=p0_prime, num_points=150)

    # Crear frames para la animación
    frames = []

    for i in range(1, len(p_path), 3):  # Cada 3 puntos para suavizar la animación
        frame_data = []

        # Trayectoria hasta el punto actual
        frame_data.append(go.Scatter3d(
            x=p_path[:i],
            y=q_path[:i],
            z=v_path[:i],
            mode='lines+markers',
            name=f'Trayectoria OCR={OCR}',
            line=dict(color='green', width=6),
            marker=dict(size=5, color='green'),
            showlegend=True
        ))

        # Punto actual (resaltado)
        frame_data.append(go.Scatter3d(
            x=[p_path[i-1]],
            y=[q_path[i-1]],
            z=[v_path[i-1]],
            mode='markers',
            name='Punto Actual',
            marker=dict(size=12, color='red', symbol='diamond'),
            showlegend=True
        ))

        # CSL
        p_csl = np.linspace(10, 300, 100)
        frame_data.append(go.Scatter3d(
            x=p_csl,
            y=model.csl_q(p_csl),
            z=model.csl(p_csl),
            mode='lines',
            name='CSL',
            line=dict(color='red', width=4, dash='dot'),
            showlegend=True
        ))

        frames.append(go.Frame(data=frame_data, name=str(i)))

    # Crear figura inicial
    fig = go.Figure(data=frames[0].data, frames=frames)

    # Botones de animación
    fig.update_layout(
        updatemenus=[
            dict(
                type='buttons',
                showactive=False,
                buttons=[
                    dict(label='▶ Play',
                         method='animate',
                         args=[None, dict(frame=dict(duration=50, redraw=True),
                                         fromcurrent=True,
                                         mode='immediate')]),
                    dict(label='⏸ Pause',
                         method='animate',
                         args=[[None], dict(frame=dict(duration=0, redraw=False),
                                           mode='immediate',
                                           transition=dict(duration=0))])
                ],
                x=0.1, y=0
            )
        ],
        title=f'Animación de Trayectoria de Esfuerzos (OCR={OCR})',
        scene=dict(
            xaxis_title="p' (kPa)",
            yaxis_title="q (kPa)",
            zaxis_title="v",
            xaxis=dict(autorange=True),  # Izquierda a derecha
            yaxis=dict(autorange=True),  # Abajo a arriba
            zaxis=dict(autorange=True),  # Abajo a arriba
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.3))
        ),
        width=1200,
        height=800
    )

    return fig


def create_2d_projections(model):
    """
    Crea proyecciones 2D tradicionales (v-ln(p'), q-p')
    """

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Plano v - ln(p\')', 'Plano q - p\''),
        specs=[[{'type': 'scatter'}, {'type': 'scatter'}]]
    )

    p_prime = np.linspace(10, 300, 100)

    # Subplot 1: v vs ln(p')
    # NCL
    fig.add_trace(
        go.Scatter(x=np.log(p_prime), y=model.ncl(p_prime),
                   mode='lines', name='NCL',
                   line=dict(color='blue', width=2, dash='dash')),
        row=1, col=1
    )

    # CSL
    fig.add_trace(
        go.Scatter(x=np.log(p_prime), y=model.csl(p_prime),
                   mode='lines', name='CSL',
                   line=dict(color='red', width=2)),
        row=1, col=1
    )

    # URLs para diferentes OCR
    for ocr in [2, 4, 8]:
        p_c = ocr * 50
        v_c = model.ncl(p_c)
        p_url = np.linspace(10, p_c, 50)
        v_url = model.url(p_url, v_c, p_c)

        fig.add_trace(
            go.Scatter(x=np.log(p_url), y=v_url,
                       mode='lines', name=f'URL (OCR={ocr})',
                       line=dict(width=1.5, dash='dot')),
            row=1, col=1
        )

    # Subplot 2: q vs p'
    # CSL
    fig.add_trace(
        go.Scatter(x=p_prime, y=model.csl_q(p_prime),
                   mode='lines', name='CSL',
                   line=dict(color='red', width=2)),
        row=1, col=2
    )

    # Trayectorias
    for ocr, color in zip([1, 2, 4, 8], ['green', 'orange', 'purple', 'brown']):
        p_path, q_path, _ = model.generate_stress_path(OCR=ocr, p0_prime=50)

        fig.add_trace(
            go.Scatter(x=p_path, y=q_path,
                       mode='lines+markers', name=f'OCR={ocr}',
                       line=dict(color=color, width=2),
                       marker=dict(size=4)),
            row=1, col=2
        )

    fig.update_xaxes(title_text="ln(p') [kPa]", autorange=True, row=1, col=1)
    fig.update_yaxes(title_text="v (Volumen Específico)", autorange=True, row=1, col=1)
    fig.update_xaxes(title_text="p' [kPa]", autorange=True, row=1, col=2)
    fig.update_yaxes(title_text="q [kPa]", autorange=True, row=1, col=2)

    fig.update_layout(
        title='Proyecciones 2D del Modelo del Estado Crítico',
        height=600,
        width=1400,
        showlegend=True
    )

    return fig


# ============================================================================
# PROGRAMA PRINCIPAL
# ============================================================================

if __name__ == "__main__":

    print("=" * 70)
    print("  VISUALIZACIÓN 3D DEL MODELO DEL ESTADO CRÍTICO PARA ARCILLAS")
    print("=" * 70)
    print()

    # Parámetros típicos para arcilla (puedes modificarlos)
    print("Parámetros del modelo (valores típicos para arcilla):")
    print("-" * 70)

    lambda_param = 0.20  # Pendiente NCL
    kappa = 0.04         # Pendiente URL
    M = 1.0              # Pendiente CSL (φ' ≈ 25°)
    gamma = 2.7          # Intercepto CSL

    print(f"  lambda - Pendiente NCL              : {lambda_param}")
    print(f"  kappa  - Pendiente URL              : {kappa}")
    print(f"  M      - Pendiente CSL (p'-q)       : {M}")
    print(f"  gamma  - Intercepto CSL             : {gamma}")
    print()

    # Relación entre e y v
    print("Nota: v = 1 + e (volumen específico = 1 + relación de vacíos)")
    print()

    # Crear modelo
    model = CriticalStateModel(
        lambda_param=lambda_param,
        kappa=kappa,
        M=M,
        gamma=gamma
    )

    print("Generando visualizaciones...")
    print()

    # 1. Visualización 3D completa
    print("[1/3] Creando visualizacion 3D interactiva...")
    fig_3d = create_3d_visualization(model, show_animation=True)
    fig_3d.write_html("modelo_estado_critico_3d.html")
    print("      > Guardado: modelo_estado_critico_3d.html")

    # 2. Animación de trayectoria
    print("[2/3] Creando animacion de trayectoria de esfuerzos...")
    fig_anim = create_animated_stress_path(model, OCR=4, p0_prime=50)
    fig_anim.write_html("animacion_trayectoria.html")
    print("      > Guardado: animacion_trayectoria.html")

    # 3. Proyecciones 2D
    print("[3/3] Creando proyecciones 2D tradicionales...")
    fig_2d = create_2d_projections(model)
    fig_2d.write_html("proyecciones_2d.html")
    print("      > Guardado: proyecciones_2d.html")

    print()
    print("=" * 70)
    print("  ¡COMPLETADO!")
    print("=" * 70)
    print()
    print("Archivos generados:")
    print("  1. modelo_estado_critico_3d.html  - Visualización 3D completa")
    print("  2. animacion_trayectoria.html     - Animación de trayectoria")
    print("  3. proyecciones_2d.html           - Vistas 2D tradicionales")
    print()
    print("Abre los archivos HTML en tu navegador para visualizar.")
    print("Puedes rotar, zoom y explorar las visualizaciones 3D interactivas.")
    print()

    # Mostrar en navegador (opcional)
    # Comentado para evitar que se quede bloqueado
    # try:
    #     fig_3d.show()
    # except:
    #     print("Nota: Abre manualmente los archivos HTML en tu navegador.")
