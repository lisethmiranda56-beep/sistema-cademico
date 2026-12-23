import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Almacenamiento en memoria (sin usar archivos ni rutas locales)
estudiantes = []
totales = {
    "total_estudiantes": 0,
    "aprobados": 0,
    "reprobados": 0,
}


def evaluar_estudiante(nombre, apellido, nota_medio_ciclo, nota_fin_ciclo, puntaje_asistencia, nota_recuperacion=None):
    promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2
    promedio_final = promedio_ciclo
    estado = ""
    motivo = ""

    if puntaje_asistencia < 75:
        estado = "Reprobado"
        motivo = "El estudiante reprueba por falta"
        promedio_final = None
    elif promedio_ciclo < 4:
        estado = "Reprobado"
        motivo = "El estudiante reprueba por notas"
    elif promedio_ciclo >= 7:
        estado = "Aprobado"
        motivo = "El estudiante aprueba con nota de medio ciclo y fin de ciclo"
    else:
        # Recuperación obligatoria (4 <= promedio_ciclo < 7)
        if nota_recuperacion is None:
            return {
                "requiere_recuperacion": True,
                "promedio_ciclo": promedio_ciclo,
            }
        promedio_recuperacion = (promedio_ciclo + nota_recuperacion) / 2
        promedio_final = promedio_recuperacion
        if promedio_recuperacion >= 7:
            estado = "Aprobado"
            motivo = "El estudiante aprueba con el examen de recuperación"
        else:
            estado = "Reprobado"
            motivo = "El estudiante reprueba por notas con examen de recuperación"

    return {
        "requiere_recuperacion": False,
        "nombre": nombre,
        "apellido": apellido,
        "nota_medio_ciclo": nota_medio_ciclo,
        "nota_fin_ciclo": nota_fin_ciclo,
        "puntaje_asistencia": puntaje_asistencia,
        "promedio_ciclo": promedio_ciclo,
        "nota_recuperacion": nota_recuperacion,
        "promedio_final": promedio_final,
        "estado": estado,
        "motivo": motivo,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    mensaje_recuperacion = None
    datos_previos = None

    if request.method == "POST":
        accion = request.form.get("accion")

        if accion == "reiniciar":
            estudiantes.clear()
            totales["total_estudiantes"] = 0
            totales["aprobados"] = 0
            totales["reprobados"] = 0
            return redirect(url_for("index"))

        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        nota_medio_ciclo = float(request.form.get("nota_medio_ciclo", 0))
        nota_fin_ciclo = float(request.form.get("nota_fin_ciclo", 0))
        puntaje_asistencia = float(request.form.get("puntaje_asistencia", 0))
        rec_raw = request.form.get("nota_recuperacion", "").strip()
        nota_recuperacion = float(rec_raw) if rec_raw != "" else None

        resultado = evaluar_estudiante(
            nombre,
            apellido,
            nota_medio_ciclo,
            nota_fin_ciclo,
            puntaje_asistencia,
            nota_recuperacion,
        )

        if resultado["requiere_recuperacion"]:
            mensaje_recuperacion = (
                f"{nombre} {apellido} obtuvo promedio de ciclo "
                f"{resultado['promedio_ciclo']:.2f}. El estudiante debe dar la prueba de recuperación."
            )
            datos_previos = {
                "nombre": nombre,
                "apellido": apellido,
                "nota_medio_ciclo": nota_medio_ciclo,
                "nota_fin_ciclo": nota_fin_ciclo,
                "puntaje_asistencia": puntaje_asistencia,
            }
        else:
            estudiantes.append(resultado)
            totales["total_estudiantes"] += 1
            if resultado["estado"] == "Aprobado":
                totales["aprobados"] += 1
            else:
                totales["reprobados"] += 1
            return redirect(url_for("index"))

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        totales=totales,
        mensaje_recuperacion=mensaje_recuperacion,
        datos_previos=datos_previos,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)