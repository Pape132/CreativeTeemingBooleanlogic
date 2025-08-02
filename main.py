#ENUNCIADO 
# crear una aplicación en python que permita a los usuarios ingresar electrodomésticos que utilizan diariamente, especificando su potencia y el número de horas que se usan. 
# con esto la app tiene que calcular el consumo diario y mensual de los electrodomésticos
#  las emisiones de carbono del consumo de los electrodomésticos
# sumar el consumo toral diario con todos los electrodomésticos registrados,
# comparar el consumo toral diario con el valor normal y Si el consumo supera este límite registrar automáticamente la información en un archivo y guardar todos los registros en otro para mantener un historial
# permitir consultar el historial con un resumen de consumo total y emisiones.

# ADORNAR Y MEJORAR INTERFAZ USUARIO AL TERMINAR TODO
# NO ESTA TERMINADO
# NO COMPILADO O TESTEADO

import datetime
import os
import csv

emision_carbono = 0.475  # kg de carbono por kwh
kwh_diario = 3.5
archi_historial = "historial_consumo.txt"
archi_excesos = "registro_excesos.txt"

# init creara archivos que no existen, esto para evitar el error como: archivo no encontrado
def init_archivos():
    # historial general
    if not os.path.exists(archi_historial):
        with open(archi_historial, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["fecha", "usuario", "total_kWh", "emisiones_kg", "excedido"])
    # detalle artefactos
    if not os.path.exists(archi_detalle):
        with open(archi_detalle, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "fecha", "usuario", "nombre",
                "potencia_w", "horas", "consumo_kWh",
                "emisiones_kg", "excedido"
            ])

#procedimiento para guardar los registros del dia 
def guardar_registros(usuario, fecha,
                      registros, total_kWh, emisiones_diarias, excedido):
    # archivo principal: resumen por día
    with open(archi_historial, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([fecha.isoformat(), usuario,
                         f"{total_kWh:.3f}",
                         f"{emisiones_diarias:.3f}", excedido])
    # archivo de detalle: registro por artefacto
    with open(archi_detalle, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for nombre, potencia, horas, consumo_wh in registros:
            kWh = consumo_wh / 1000.0
            emis = kWh * emision_carbono
            writer.writerow([
                fecha.isoformat(), usuario, nombre,
                f"{potencia:.1f}", f"{horas:.2f}",
                f"{kWh:.3f}", f"{emis:.3f}", excedido
            ])
    # archivo de excesos
    if excedido:
        with open(archi_excesos, "a", encoding="utf-8") as log:
            log.write(f"{fecha.isoformat()}, {usuario}, consumo={total_kWh:.3f} kWh, "
                      f"emisiones={emisiones_diarias:.3f} kg CO₂, excedido=True\n")

#para consultar el historial general
def consultar_historial(usuario):
    try:
        with open(archi_historial, newline="", encoding="utf-8") as f:
            lector = csv.DictReader(f)
            data = list(lector)
    except FileNotFoundError:
        print("No hay historial todavía.")
        return

    if not data:
        print("No hay registros en el historial.")
        return

    print(f"\n–– Historial completo de consumo y emisiones ({len(data)} días) ––")
    total = sum(float(r["total_kWh"]) for r in data)
    total_emis = sum(float(r["emisiones_kg"]) for r in data)
    print(f" Consumo total acumulado: {total:.2f} kWh")
    print(f" Emisiones totales estimadas: {total_emis:.2f} kg CO₂")
    print("\nDías en que se excedió el límite diario:")
    for r in data:
        if r["excedido"] == "True":
            print(f" • {r['fecha']} ({r['usuario']}): "
                  f"{r['total_kWh']} kWh, emisiones = {r['emisiones_kg']} kg CO₂")

#este procedimiento consulta el historial por artefacto
def consultar_detalle(usuario):
    try:
        with open(archi_detalle, newline="", encoding="utf-8") as f:
            lector = csv.DictReader(f)
            datos = list(lector)
    except FileNotFoundError:
        print("No existe el archivo de detalle.")
        return

    if not datos:
        print("El archivo de detalle está vacío.")
        return

    fechas_usuario = sorted({r["fecha"] for r in datos if r["usuario"] == usuario})
    print(f"\n Detalle por artefacto para usuario '{usuario}'")
    for fecha in fechas_usuario:
        lista = [r for r in datos if r["fecha"] == fecha and r["usuario"] == usuario]
        total_kWh = sum(float(r["consumo_kWh"]) for r in lista)
        total_emis = sum(float(r["emisiones_kg"]) for r in lista)
        print(f"\n Fecha: {fecha}")
        print(f"   Consumo total: {total_kWh:.2f} kWh → emisiones: {total_emis:.2f} kg CO₂")
        print("   Artefactos:")
        for r in lista:
            flag = "[Advertencia: consumo excedido]" if r["excedido"] == "True" else ""
            print(f"     – {r['nombre']}: {r['consumo_kWh']} kWh --> {r['emisiones_kg']} kg{flag}")



def main(): 

    init_archivos

    # usuario
    usuario = input("Ingrese su nombre de usuario: ")

    while True:
        print("\n==== MENÚ ====")
        print("1) Registrar consumo diario")
        print("2) Consultar historial general")
        print("3) Consultar detalle por artefacto")
        print("4) Salir")
        opcion = input("Elegí opción (1‑4): ").strip()

        if opcion == "1":
            print("\nIngrese los datos de los electrodomésticos que utiliza diariamente.")
            total_diario_wh = 0
            registros = []

            while True:
                nombre_dispo = input("Nombre del electrodoméstico (o 'FIN' para terminar): ")
                if nombre_dispo.lower() == "fin":
                    break

                try:
                    potencia = float(input(f"Ingrese la potencia en watts de '{nombre_dispo}': "))
                    horas = float(input(f"Ingrese las horas de uso diario de '{nombre_dispo}': "))

                    consu_dispo = potencia * horas   # en Wh
                    total_diario_wh += consu_dispo
                    registros.append((nombre_dispo, potencia, horas, consu_dispo))

                    print(f"{nombre_dispo} consume {consu_dispo:.2f} Wh diarios.\n")

                except ValueError:
                    print("Entrada inválida. Ingrese solo números válidos.\n")

            # calculos
            total_kwh_diario = total_diario_wh / 1000
            total_kwh_mensual = total_kwh_diario * 30

            emisiones_diarias = total_kwh_diario * emision_carbono
            emisiones_mensuales = total_kwh_mensual * emision_carbono

            fecha = datetime.date.today()

            print("\n=== RESULTADOS ===")
            print(f"Consumo total diario: {total_kwh_diario:.2f} kWh")
            print(f"Consumo mensual aproximado: {total_kwh_mensual:.2f} kWh")
            print(f"Emisiones diarias estimadas de CO₂: {emisiones_diarias:.2f} kg")
            print(f"Emisiones mensuales estimadas de CO₂: {emisiones_mensuales:.2f} kg")

            excedido = total_kwh_diario > kwh_diario
            print(f"{'¡Excedido!' if excedido else ' Dentro del límite diario'} "
            f"({kwh_diario:.1f} kWh)\n")

            guardar_registros(usuario, fecha, registros,
            total_kwh_diario, emisiones_diarias, excedido)

        elif opcion == "2":
            consultar_historial(usuario)
        elif opcion == "3":
            consultar_detalle(usuario)

        elif opcion == "4":
            print("¡Hasta luego!")
            break

        else:
            print("Opción inválida. Por favor elige 1‑4.")


if __name__ == "__main__":
     main()