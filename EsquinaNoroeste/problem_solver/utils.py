import pandas as pd
import matplotlib.pyplot as plt
import io
import base64

def resolver_problema(datos):
    """
    datos: lista de diccionarios, por ejemplo:
    [
        {'x': 1, 'y': 2},
        {'x': 2, 'y': 4},
        ...
    ]
    """
    # Crear DataFrame
    df = pd.DataFrame(datos)
    
    # Generar tabla (puede ser HTML para mostrar en plantilla)
    tabla_html = df.to_html(index=False)
    
    # Crear gráfica
    plt.figure()
    plt.plot(df['x'], df['y'], marker='o')
    plt.title("Gráfica de ejemplo")
    plt.xlabel("X")
    plt.ylabel("Y")
    
    # Guardar gráfica en base64 para mostrar en web
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close()
    
    return tabla_html, img_base64
