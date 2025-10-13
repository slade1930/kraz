from django.shortcuts import render
import matplotlib.pyplot as plt
import networkx as nx
import io, base64
from .forms import MatrixForm


def transporte(request):
    if request.method == "POST":
        step = request.POST.get("step", "1")

        # --- Paso 1: Selección de tamaño de la matriz ---
        if step == "1":
            form = MatrixForm(request.POST)
            if form.is_valid():
                origenes = form.cleaned_data["origenes"]
                destinos = form.cleaned_data["destinos"]

                # Crear listas para bucles en la plantilla
                origenes_list = list(range(origenes))
                destinos_list = list(range(destinos))

                return render(
                    request,
                    "problem_solver/transporte.html",
                    {
                        "step": 2,
                        "origenes": origenes,
                        "destinos": destinos,
                        "origenes_list": origenes_list,
                        "destinos_list": destinos_list,
                    },
                )
            return render(
                request, "problem_solver/transporte.html", {"form": form, "step": 1}
            )

        # --- Paso 2: Ingreso de datos en la matriz ---
        elif step == "2":
            origenes = int(request.POST.get("origenes"))
            destinos = int(request.POST.get("destinos"))

            # Leer costos dinámicamente
            costos = []
            for i in range(origenes):
                fila = request.POST.getlist(f"costo_{i}[]")
                if len(fila) != destinos:
                    # Rellenar con ceros si el usuario no ingresó todos los campos
                    fila += ["0"] * (destinos - len(fila))
                costos.append([int(x) for x in fila])

            # Leer oferta y demanda
            oferta = [int(x) for x in request.POST.getlist("oferta[]")]
            demanda = [int(x) for x in request.POST.getlist("demanda[]")]

            # Nombres automáticos de proveedores y destinos
            proveedores = [f"P{i+1}" for i in range(origenes)]
            destinos_nombres = [f"D{j+1}" for j in range(destinos)]

            # --- Método Esquina Noroeste ---
            asignacion = [[0] * destinos for _ in range(origenes)]
            oferta_rest = oferta.copy()
            demanda_rest = demanda.copy()

            i = j = 0
            while i < origenes and j < destinos:
                flujo = min(oferta_rest[i], demanda_rest[j])
                asignacion[i][j] = flujo
                oferta_rest[i] -= flujo
                demanda_rest[j] -= flujo
                if oferta_rest[i] == 0:
                    i += 1
                elif demanda_rest[j] == 0:
                    j += 1

            # Preparar datos para la tabla
            tabla_datos = []
            for i in range(origenes):
                fila = {
                    "nombre": f"Planta {i+1}",
                    "valores": asignacion[i],
                    "oferta": oferta[i],
                }
                tabla_datos.append(fila)

            # Calcular costo total
            costo_total = 0
            for i in range(origenes):
                for j in range(destinos):
                    costo_total += costos[i][j] * asignacion[i][j]

            # Calcular total de asignaciones
            total_asignaciones = sum(sum(fila) for fila in asignacion)

            # --- Grafo ---
            G = nx.DiGraph()
            for p in proveedores:
                G.add_node(p, bipartite=0)
            for d in destinos_nombres:
                G.add_node(d, bipartite=1)
            for i, p in enumerate(proveedores):
                for j, d in enumerate(destinos_nombres):
                    if asignacion[i][j] > 0:
                        etiqueta = f"{asignacion[i][j]} @ {costos[i][j]}"
                        G.add_edge(p, d, label=etiqueta, weight=asignacion[i][j])

            pos = {}
            pos.update((p, (0, i)) for i, p in enumerate(proveedores))
            pos.update((d, (1, j)) for j, d in enumerate(destinos_nombres))

            fig, ax = plt.subplots(figsize=(8, 5))
            nx.draw(
                G,
                pos,
                with_labels=True,
                node_size=1500,
                node_color="skyblue",
                font_size=10,
                ax=ax,
                arrows=True,
                connectionstyle="arc3,rad=0.1",
            )
            labels = nx.get_edge_attributes(G, "label")
            nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=9)

            buf = io.BytesIO()
            plt.tight_layout()
            plt.savefig(buf, format="png")
            buf.seek(0)
            grafica_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")
            plt.close(fig)

            # Crear lista de índices para iterar en la plantilla
            destinos_range = range(destinos)

            return render(
                request,
                "problem_solver/result.html",
                {
                    "grafica": grafica_base64,
                    "resultado": "Solución usando el Método de la Esquina Noroeste",
                    "tabla_datos": tabla_datos,
                    "demanda": demanda,
                    "total_oferta": sum(oferta),
                    "total_demanda": sum(demanda),
                    "costo_total": costo_total,
                    "total_asignaciones": total_asignaciones,
                    "origenes": origenes,
                    "destinos": destinos_range,  # Cambiado a range para iterar
                    "destinos_count": destinos,  # Mantener el valor numérico si es necesario
                    "destinos_nombres": destinos_nombres,
                },
            )

    else:
        # GET: mostrar formulario de paso 1
        form = MatrixForm()
        return render(
            request, "problem_solver/transporte.html", {"form": form, "step": 1}
        )


def home(request):
    return render(request, "problem_solver/home.html")
