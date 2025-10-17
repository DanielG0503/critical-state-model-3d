"""
Parámetros típicos del Modelo del Estado Crítico para diferentes tipos de arcillas

Fuentes:
- Muir Wood, D. (1990). Soil Behaviour and Critical State Soil Mechanics
- Schofield & Wroth (1968). Critical State Soil Mechanics
- Atkinson & Bransby (1978). The Mechanics of Soils
"""

# Diccionario con parámetros de diferentes arcillas
PARAMETROS_ARCILLAS = {

    # Arcilla de Londres (London Clay)
    "london_clay": {
        "lambda_param": 0.161,
        "kappa": 0.062,
        "M": 0.89,  # φ' ≈ 22°
        "gamma": 2.89,
        "descripcion": "Arcilla de Londres - Arcilla sobreconsolidada típica"
    },

    # Arcilla de Weald
    "weald_clay": {
        "lambda_param": 0.093,
        "kappa": 0.025,
        "M": 1.00,  # φ' ≈ 25°
        "gamma": 2.38,
        "descripcion": "Arcilla de Weald - Arcilla rígida"
    },

    # Caolín (Kaolin)
    "kaolin": {
        "lambda_param": 0.28,
        "kappa": 0.05,
        "M": 0.95,  # φ' ≈ 24°
        "gamma": 3.40,
        "descripcion": "Caolín - Arcilla altamente compresible"
    },

    # Arcilla de Boston (Boston Blue Clay)
    "boston_blue_clay": {
        "lambda_param": 0.21,
        "kappa": 0.04,
        "M": 0.85,  # φ' ≈ 21°
        "gamma": 2.85,
        "descripcion": "Boston Blue Clay - Arcilla marina sensitiva"
    },

    # Arcilla remoldeada (Remolded Clay - típica)
    "remolded_clay": {
        "lambda_param": 0.20,
        "kappa": 0.04,
        "M": 1.00,  # φ' ≈ 25°
        "gamma": 2.70,
        "descripcion": "Arcilla remoldeada típica (valores genéricos)"
    },

    # Bentonita (Bentonite)
    "bentonite": {
        "lambda_param": 0.35,
        "kappa": 0.08,
        "M": 0.75,  # φ' ≈ 18°
        "gamma": 4.50,
        "descripcion": "Bentonita - Arcilla expansiva, altamente plástica"
    },

    # Arcilla de Drammen (Noruega)
    "drammen_clay": {
        "lambda_param": 0.13,
        "kappa": 0.03,
        "M": 0.92,  # φ' ≈ 23°
        "gamma": 2.55,
        "descripcion": "Arcilla de Drammen - Arcilla marina"
    },

    # Limo arcilloso (Clayey Silt)
    "clayey_silt": {
        "lambda_param": 0.10,
        "kappa": 0.02,
        "M": 1.20,  # φ' ≈ 30°
        "gamma": 2.20,
        "descripcion": "Limo arcilloso - Menos plástico que arcillas puras"
    },

    # Arcilla blanda mexicana (México City Clay)
    "mexico_city_clay": {
        "lambda_param": 0.45,
        "kappa": 0.10,
        "M": 0.70,  # φ' ≈ 17°
        "gamma": 5.00,
        "descripcion": "Arcilla de Ciudad de México - Muy compresible, alta plasticidad"
    },

    # Arcilla de San Francisco Bay
    "sf_bay_mud": {
        "lambda_param": 0.25,
        "kappa": 0.05,
        "M": 0.88,  # φ' ≈ 22°
        "gamma": 3.20,
        "descripcion": "San Francisco Bay Mud - Arcilla marina blanda"
    }
}


def print_parametros():
    """Imprime todos los parámetros disponibles"""
    print("\n" + "="*80)
    print("PARÁMETROS DEL MODELO DEL ESTADO CRÍTICO PARA DIFERENTES ARCILLAS")
    print("="*80 + "\n")

    for nombre, params in PARAMETROS_ARCILLAS.items():
        print(f"\n{params['descripcion']}")
        print("-" * 80)
        print(f"  Nombre clave    : {nombre}")
        print(f"  λ (lambda)      : {params['lambda_param']:.3f}  (Pendiente NCL)")
        print(f"  κ (kappa)       : {params['kappa']:.3f}  (Pendiente URL)")
        print(f"  M               : {params['M']:.2f}   (Pendiente CSL)")
        print(f"  Γ (gamma)       : {params['gamma']:.2f}   (Intercepto CSL)")

        # Calcular ángulo de fricción aproximado
        import math
        phi_rad = math.asin(3 * params['M'] / (6 + params['M']))
        phi_deg = math.degrees(phi_rad)
        print(f"  φ' (estimado)   : {phi_deg:.1f}°  (Ángulo de fricción crítico)")


def get_parametros(nombre_arcilla):
    """
    Obtiene los parámetros de una arcilla específica

    Parámetros:
    -----------
    nombre_arcilla : str
        Nombre clave de la arcilla (ver PARAMETROS_ARCILLAS.keys())

    Retorna:
    --------
    dict : Diccionario con los parámetros
    """
    if nombre_arcilla not in PARAMETROS_ARCILLAS:
        raise ValueError(f"Arcilla '{nombre_arcilla}' no encontrada. "
                        f"Opciones disponibles: {list(PARAMETROS_ARCILLAS.keys())}")

    return PARAMETROS_ARCILLAS[nombre_arcilla]


# Ejemplo de uso
if __name__ == "__main__":
    print_parametros()

    print("\n\n" + "="*80)
    print("EJEMPLO DE USO CON CRITICAL_STATE_3D.PY")
    print("="*80 + "\n")

    print("Para usar estos parámetros en tu visualización:\n")
    print("""
from parametros_arcillas import get_parametros
from critical_state_3d import CriticalStateModel, create_3d_visualization

# Seleccionar arcilla
params = get_parametros('london_clay')

# Crear modelo
model = CriticalStateModel(
    lambda_param=params['lambda_param'],
    kappa=params['kappa'],
    M=params['M'],
    gamma=params['gamma']
)

# Generar visualización
fig = create_3d_visualization(model)
fig.write_html('london_clay_3d.html')
fig.show()
""")

    print("\nArcillas disponibles:")
    for key in PARAMETROS_ARCILLAS.keys():
        print(f"  - {key}")
