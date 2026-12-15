"""Cobertura diferencial basada en archivos que produjeron unidades evaluables."""


def differential_coverage(changed, evaluated, compatible):
    changed, evaluated, compatible = set(changed), set(evaluated), set(compatible)
    return {
        "archivos_modificados_evaluados": sorted(changed & evaluated),
        "archivos_modificados_compatibles": sorted(changed & compatible),
        "archivos_modificados_no_evaluados": sorted((changed & compatible) - evaluated),
        "archivos_modificados_no_compatibles": sorted(changed - compatible),
    }
