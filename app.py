import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Clasificador de T",
    layout="wide"
)

EJEMPLOS = {
    "T clásica": (
        [1,1,1,1,1,
         0,0,1,0,0,
         0,0,1,0,0,
         0,0,1,0,0,
         0,0,1,0,0], True
    ),
    "T ancha": (
        [0,1,1,1,0,
         0,0,1,0,0,
         0,0,1,0,0,
         0,0,1,0,0,
         0,0,1,0,0], True
    ),
    "T pequeña": (
        [0,1,1,1,0,
         0,0,1,0,0,
         0,0,1,0,0,
         0,0,0,0,0,
         0,0,0,0,0], True
    ),
    "Cruz": (
        [0,0,1,0,0,
         0,0,1,0,0,
         1,1,1,1,1,
         0,0,1,0,0,
         0,0,1,0,0], False
    ),
    "Línea vertical": (
        [0,0,1,0,0,
         0,0,1,0,0,
         0,0,1,0,0,
         0,0,1,0,0,
         0,0,1,0,0], False
    ),
    "L": (
        [0,0,1,0,0,
         0,0,1,0,0,
         1,1,1,1,1,
         0,0,0,0,0,
         0,0,0,0,0], False
    )
}

PESOS_INICIALES = [
    4,  4,  4,  4,  4,
   -2, -2,  3, -2, -2,
   -2, -2,  3, -2, -2,
   -2, -2,  3, -2, -2,
   -2, -2,  3, -2, -2
]

if "pesos" not in st.session_state:
    st.session_state.pesos = list(PESOS_INICIALES)

def resetear_pesos():
    st.session_state.pesos = list(PESOS_INICIALES)

def calcular_operacion(imagen, pesos):
    total = 0
    elementos = []
    for i in range(25):
        if imagen[i] == 1:
            total += pesos[i]
            elementos.append(str(int(pesos[i])))
    
    if not elementos:
        return 0, "0"
    
    formula = " + ".join(elementos).replace("+ -", "- ")
    return total, formula

def clasificar(puntaje, umbral):
    return puntaje > umbral

def dibujar_matriz_brillo(imagen, pesos):
    for fila in range(5):
        columnas = st.columns(5)
        for col in range(5):
            indice = fila * 5 + col
            peso_actual = pesos[indice]
            
            if imagen[indice] == 1:
                if peso_actual > 0:
                    columnas[col].markdown("### 🟩")
                elif peso_actual < 0:
                    columnas[col].markdown("### 🟥")
                else:
                    columnas[col].markdown("### 🟨")
            else:
                columnas[col].markdown("### ⬛")

st.title("🔤 Clasificador de Patrones 'T'")
st.write("Un modelo de perceptrón monocapa interactivo desarrollado en Python puro.")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("⚙️ Parámetros del Modelo")
    
    umbral = st.slider(
        "Umbral de Decisión (Threshold)",
        min_value=-20.0,
        max_value=50.0,
        value=10.0,
        step=0.5
    )
    
    if st.button("🔄 Restablecer Pesos"):
        resetear_pesos()
        st.rerun()
        
    st.write("### 🧠 Editar Matriz de Pesos")
    for fila in range(5):
        columnas = st.columns(5)
        for col in range(5):
            indice = fila * 5 + col
            val_previo = float(st.session_state.pesos[indice])
            
            nuevo_val = columnas[col].number_input(
                f"W{indice}",
                value=val_previo,
                step=1.0,
                label_visibility="collapsed",
                key=f"w_input_{indice}"
            )
            
            if nuevo_val != val_previo:
                st.session_state.pesos[indice] = nuevo_val
                st.rerun()

with col2:
    st.subheader("🖼️ Visualización y Análisis")
    
    opcion = st.selectbox(
        "Seleccionar patrón de prueba:",
        list(EJEMPLOS.keys()),
        key="selector_imagen"
    )
    
    imagen, es_t_real = EJEMPLOS[opcion]
    
    st.write("**Visualización del Patrón (Brillo por Peso):**")
    dibujar_matriz_brillo(imagen, st.session_state.pesos)
    
    st.caption("Leyenda de Brillo: ⬛ Apagado | 🟩 Activo (Suma puntos) | 🟥 Activo (Resta puntos) | 🟨 Activo (Neutro)")
    st.divider()
    
    puntaje, formula_texto = calcular_operacion(imagen, st.session_state.pesos)
    decision = clasificar(puntaje, umbral)
    
    st.write("### 🔍 Evaluación Matemática")
    st.info(f"**Cálculo del Puntaje:** \nSumatoria de pesos activos: `{formula_texto}` = **{puntaje}**")
    
    c_p, c_u = st.columns(2)
    c_p.metric("Puntaje Final", puntaje)
    c_u.metric("Umbral Fijado", umbral)
    
    st.write(f"**Condición de activación:** ¿ `{puntaje} > {umbral}` ?")
    
    if decision:
        st.success("🤖 **Predicción del Sistema:** Es una T")
    else:
        st.error("🤖 **Predicción del Sistema:** NO es una T")
        
    esperado = "T" if es_t_real else "No T"
    obtenido = "T" if decision else "No T"
    
    if esperado == obtenido:
        st.success("🎯 **Estado:** Clasificación Correcta")
    else:
        st.error("💥 **Estado:** Clasificación Incorrecta")

st.divider()

st.subheader("📊 Evaluación del Dataset")

tabla_resultados = []
tp, tn, fp, fn = 0, 0, 0, 0
puntajes_t = []
puntajes_no_t = []

for nombre, (img, es_t) in EJEMPLOS.items():
    p, _ = calcular_operacion(img, st.session_state.pesos)
    pred = clasificar(p, umbral)
    
    if es_t:
        puntajes_t.append(p)
        if pred: tp += 1
        else: fn += 1
    else:
        puntajes_no_t.append(p)
        if not pred: tn += 1
        else: fp += 1
        
    tabla_resultados.append({
        "Patrón": nombre,
        "Clase Real": "T" if es_t else "No T",
        "Puntaje Obtenido": p,
        "Predicción": "T" if pred else "No T",
        "Resultado": "Correcto ✅" if ("T" if es_t else "No T") == ("T" if pred else "No T") else "Error ❌"
    })

st.dataframe(pd.DataFrame(tabla_resultados), use_container_width=True)

m1, m2, m3 = st.columns(3)
m1.metric("Aciertos Totales", tp + tn)
m2.metric("Errores Totales", fp + fn)
precision = ((tp + tn) / len(EJEMPLOS)) * 100
m3.metric("Precisión General", f"{precision:.0f}%")

st.divider()

st.subheader("💡 Análisis de Separabilidad")
min_t = min(puntajes_t) if puntajes_t else 0
max_no_t = max(puntajes_no_t) if puntajes_no_t else 0

if max_no_t < min_t:
    umbral_sugerido = (min_t + max_no_t) / 2
    st.success(f"Existe una separación perfecta entre las clases. Umbral sugerido: **{umbral_sugerido:.1f}**")
else:
    st.warning("Los pesos actuales no permiten una separación perfecta. Hay solapamiento entre las puntuaciones de muestras positivas y negativas.")

st.divider()

st.subheader("📝 Reflexión Conceptual")
st.write("""
El ajuste manual de pesos y umbrales permite emular el proceso de optimización que realizan los algoritmos automáticos de aprendizaje. 

Las principales limitaciones de este sistema radican en su rigidez geométrica, ya que es altamente sensible a desfases espaciales o ruidos en los píxeles. Ejemplos que comparten el eje de simetría con el patrón objetivo representan los desafíos más grandes para el clasificador, obligando a generar penalizaciones estrictas mediante valores negativos en zonas estratégicas de la matriz.
""")