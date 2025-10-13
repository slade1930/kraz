import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
import numpy as np


def resolver_problema(datos):
    """
    datos: lista de diccionarios, por ejemplo:
    [
        {'x': 1, 'y': 2},
        {'x': 2, 'y': 4},
        ...
    ]
    """
    df = pd.DataFrame(datos)

    tabla_html = df.to_html(index=False)

    plt.figure()
    plt.plot(df["x"], df["y"], marker="o")
    plt.title("Gráfica de ejemplo")
    plt.xlabel("X")
    plt.ylabel("Y")

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    plt.close()

    return tabla_html, img_base64


def balance_problem(oferta, demanda):
    total_oferta = sum(oferta)
    total_demanda = sum(demanda)

    if total_oferta > total_demanda:
        demanda.append(total_oferta - total_demanda)
        return oferta, demanda, "Se añadió columna ficticia (demanda)."
    elif total_demanda > total_oferta:
        oferta.append(total_demanda - total_oferta)
        return oferta, demanda, "Se añadió fila ficticia (oferta)."
    else:
        return oferta, demanda, "Problema ya balanceado."


def metodo_costo_minimo(costos, oferta, demanda):
    costos_original = np.array(costos, dtype=float)
    costos_trabajo = np.array(costos, dtype=float)
    oferta = list(oferta)
    demanda = list(demanda)
    filas, columnas = costos_trabajo.shape

    asignacion = np.zeros_like(costos_trabajo)
    oferta_restante = oferta.copy()
    demanda_restante = demanda.copy()

    # Lista para almacenar iteraciones con matrices completas
    iteraciones = []
    tablas_proceso = []

    iteracion = 1
    while sum(oferta_restante) > 0 and sum(demanda_restante) > 0:
        # Encontrar el costo mínimo disponible
        mask = np.ones_like(costos_trabajo, dtype=bool)
        for i in range(filas):
            if oferta_restante[i] == 0:
                mask[i, :] = False
        for j in range(columnas):
            if demanda_restante[j] == 0:
                mask[:, j] = False

        if not np.any(mask):
            break

        # Aplicar máscara y encontrar mínimo
        costos_masked = np.where(mask, costos_trabajo, np.inf)
        idx = np.unravel_index(np.argmin(costos_masked), costos_masked.shape)
        i, j = idx

        cantidad = min(oferta_restante[i], demanda_restante[j])
        asignacion[i][j] = cantidad

        # Crear tabla del estado actual
        tabla_actual = {
            "iteracion": iteracion,
            "celda_seleccionada": (i, j),
            "costo_minimo": costos_trabajo[i][j],
            "cantidad_asignada": cantidad,
            "matriz_costos": costos_trabajo.copy(),
            "matriz_asignacion": asignacion.copy(),
            "oferta_restante": oferta_restante.copy(),
            "demanda_restante": demanda_restante.copy(),
            "celdas_disponibles": mask.copy(),
        }
        iteraciones.append(tabla_actual)
        tablas_proceso.append(tabla_actual)

        # Actualizar oferta y demanda
        oferta_restante[i] -= cantidad
        demanda_restante[j] -= cantidad

        # Marcar celdas no disponibles
        if oferta_restante[i] == 0:
            costos_trabajo[i, :] = np.inf
        if demanda_restante[j] == 0:
            costos_trabajo[:, j] = np.inf

        iteracion += 1

    # Calcular costo total usando la matriz ORIGINAL
    costo_total = np.sum(asignacion * costos_original)

    return (
        asignacion,
        costo_total,
        oferta_restante,
        demanda_restante,
        iteraciones,
        tablas_proceso,
    )


def resolver_transporte(
    costos, oferta, demanda, nombres_origen=None, nombres_destino=None
):
    # Guardar costos originales para el balanceo
    costos_original = [fila.copy() for fila in costos]

    oferta, demanda, balance_msg = balance_problem(oferta, demanda)

    # Ajustar matriz de costos si se añadió columna o fila ficticia
    if len(demanda) > len(costos[0]):
        for fila in costos:
            fila.append(0)  # columna ficticia
    if len(oferta) > len(costos):
        costos.append([0] * len(demanda))  # fila ficticia

    (
        asignacion,
        costo_total,
        oferta_restante,
        demanda_restante,
        iteraciones,
        tablas_proceso,
    ) = metodo_costo_minimo(costos, oferta, demanda)

    tabla_datos = []
    for i in range(len(oferta)):
        fila = {
            "nombre": nombres_origen[i] if nombres_origen else f"Planta {i+1}",
            "valores": asignacion[i].tolist(),
            "oferta": oferta[i],
        }
        tabla_datos.append(fila)

    desglose_costos = []
    for i in range(len(oferta)):
        for j in range(len(demanda)):
            if asignacion[i][j] > 0:
                desglose_costos.append(
                    {
                        "origen": (
                            nombres_origen[i] if nombres_origen else f"Planta {i+1}"
                        ),
                        "destino": (
                            nombres_destino[j]
                            if nombres_destino
                            else f"Ministíper {j+1}"
                        ),
                        "cantidad": asignacion[i][j],
                        "costo_unitario": costos[i][j],
                        "contribucion": asignacion[i][j] * costos[i][j],
                    }
                )

    # Preparar tablas del proceso para mostrar
    tablas_proceso_html = []
    for idx, tabla in enumerate(tablas_proceso):
        # Limitar a máximo 5 tablas o mostrar todas si son menos
        if idx < 5 or len(tablas_proceso) <= 5:
            tablas_proceso_html.append(
                {
                    "numero": idx + 1,
                    "iteracion": tabla["iteracion"],
                    "celda": f"({tabla['celda_seleccionada'][0] + 1}, {tabla['celda_seleccionada'][1] + 1})",
                    "costo_minimo": tabla["costo_minimo"],
                    "cantidad_asignada": tabla["cantidad_asignada"],
                    "matriz_costos": tabla["matriz_costos"].tolist(),
                    "matriz_asignacion": tabla["matriz_asignacion"].tolist(),
                    "oferta_restante": tabla["oferta_restante"],
                    "demanda_restante": tabla["demanda_restante"],
                    "es_final": idx == len(tablas_proceso) - 1,
                }
            )

    return {
        "resultado": "Costo mínimo resuelto",
        "tabla_datos": tabla_datos,
        "balance_msg": balance_msg,
        "desglose_costos": desglose_costos,
        "costo_total": costo_total,
        "total_oferta": sum(oferta),
        "total_demanda": sum(demanda),
        "oferta": oferta,
        "demanda": demanda,
        "iteraciones": iteraciones,
        "tablas_proceso": tablas_proceso_html,  # Nuevo: tablas del proceso
        "asignacion_final": (
            asignacion.tolist() if hasattr(asignacion, "tolist") else asignacion
        ),
        "total_iteraciones": len(tablas_proceso),
    }
