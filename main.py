#ENUNCIADO 
# crear una aplicación en python que permita a los usuarios ingresar electrodomésticos que utilizan diariamente, especificando su potencia y el número de horas que se usan. 
# con esto la app tirne que calcular el consumo diario y mensual de los electrodomésticos
#  las emisiones de carbono del consumo de los electrodomésticos
# sumar el consumo toral diario con todos los electrodomésticos registrados,
# comparar el consumo toral diario con el valor normal y Si el consumo supera este límite registrar automáticamente la información en un archivo y guardar todos los registros en otro para mantener un historial
# permitir consultar el historial con un resumen de consumo total y emisiones.


import datetime
import os
import csv

emision_carbono = 0.5  # kg de carbono por kwh
kwh_diario = 3.5
absorcion_diaria_arbol = 0.06  # kg de CO₂ absorbidos por un árbol en un día
archi_historial = "historial_consumo.txt"
archi_excesos = "registro_excesos.txt"
archi_detalle = "detalle_electrodomesticos.txt"


ELECTRODOMESTICOS_COMUNES = { # Condicional Multiple (como el segun en pseudocodigo)
    "1": {"nombre": "Refrigerador", "potencia": 150},
    "2": {"nombre": 'Televisor 32"', "potencia": 80},
    "3": {"nombre": "Microondas", "potencia": 1100},
    "4": {"nombre": "Lavadora", "potencia": 500},
    "5": {"nombre": "Aire Acondicionado", "potencia": 1500},
    "6": {"nombre": "Ventilador", "potencia": 60},
    "7": {"nombre": "PC de escritorio", "potencia": 300},
    "8": {"nombre": "Lámpara LED", "potencia": 10},
}

# init creara archivos que no existen, esto para evitar el error como: archivo no encontrado
def init_archivos():
    # historial general
    if not os.path.exists(archi_historial):
        with open(archi_historial, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["fecha", "usuario", "total_kWh", "emisiones_kg", "excedido"])
    # detalle electrodomestico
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
    # archivo de detalle: registro por electrodomestico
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

    print("\n" + "=" * 60)
    print("HISTORIAL GENERAL DE CONSUMO Y EMISIONES")
    print("=" * 60)
    total = sum(float(r["total_kWh"]) for r in data)
    total_emis = sum(float(r["emisiones_kg"]) for r in data)
    registros_usuario = [r for r in data if r["usuario"] == usuario]

    print(f"\nTotal de días registrados: {len(data)}")
    print(f"Consumo acumulado: {total:.2f} kWh")
    print(f"Emisiones acumuladas: {total_emis:.2f} kg CO₂")

    print("\nDías en que se superó el límite diario de 3.5 kWh:")
    excedidos = [r for r in registros_usuario if r["excedido"] == "True"]
    if excedidos:
        for r in excedidos:
            print(f" - {r['fecha']}: {r['total_kWh']} kWh → {r['emisiones_kg']} kg CO₂")
    else:
        print(" - Ninguno")

    print("\nEquivalencias en Kg CO₂:")
    print(f" - Distancia recorrida en automóvil: {total_emis * 2:.1f} km")
    print(f" - Días que necesitaría un árbol para absorber el CO₂: {total_emis / absorcion_diaria_arbol:.1f}")


#este procedimiento consulta el historial por electrodomestico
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
    print("\n" + "=" * 60)
    print(f"DETALLE POR ELECTRODOMÉSTICO - USUARIO: {usuario}")
    print("=" * 60)

    for fecha in fechas_usuario:
        lista = [r for r in datos if r["fecha"] == fecha and r["usuario"] == usuario]
        total_kWh = sum(float(r["consumo_kWh"]) for r in lista)
        total_emis = sum(float(r["emisiones_kg"]) for r in lista)

        print("\n" + "-" * 50)
        print(f"Fecha: {fecha}")
        print(f"Consumo total: {total_kWh:.2f} kWh")
        print(f"Emisiones totales: {total_emis:.2f} kg CO₂")
        print("Electrodomésticos registrados:")

        for r in lista:
            advertencia = " [EXCESO]" if r["excedido"] == "True" else ""
            print(f" - {r['nombre']:<20} {r['consumo_kWh']:>6} kWh → {r['emisiones_kg']:>6} kg CO₂{advertencia}")

        print("\nEquivalencias en kg CO₂:")
        print(f" - Equivalente a recorrer en auto: {total_emis * 2:.1f} km")
        print(f" - Días que necesitaría un árbol para absorber el CO₂: {total_emis / absorcion_diaria_arbol:.1f}")


def main(): 
    init_archivos()
    os.system("cls" if os.name == "nt" else "clear")  # limpia pantalla

    print("===============================================")
    print("     SISTEMA DE REGISTRO DE CONSUMO ENERGÉTICO")
    print("===============================================")
    usuario = input("Ingrese su nombre de usuario: ").strip().capitalize()

    while True:
        print("\n" + "═" * 50)
        print("MENÚ PRINCIPAL")
        print("═" * 50)
        print("1) Registrar consumo diario")
        print("2) Consultar historial general")
        print("3) Consultar detalle por electrodoméstico")
        print("4) Salir")
        opcion = input("Seleccione una opción (1‑4): ").strip()

        if opcion == "1":
            print("\nIngrese los datos de los electrodomésticos utilizados hoy.")
            total_diario_wh = 0
            registros = []

            while True:
                print("\n" + "-" * 20)
                print("Seleccione un electrodoméstico:")
                for key, value in ELECTRODOMESTICOS_COMUNES.items():
                    print(f"  {key}) {value['nombre']:<25} ({value['potencia']} W)")
                print("  0) Otro (ingresar manualmente)")
                
                print("-" * 20)
                print("Ingrese FIN para terminar la carga de electrodomésticos")

                opcion_electro = input("Opción: ").strip()

                nombre_dispo = ""
                potencia = 0.0

                if opcion_electro.lower() == 'fin':
                    break

                elif opcion_electro in ELECTRODOMESTICOS_COMUNES:
                    info = ELECTRODOMESTICOS_COMUNES[opcion_electro]
                    nombre_dispo = info['nombre']
                    potencia = float(info['potencia'])
                    print(f"→ Seleccionado: {nombre_dispo}")

                elif opcion_electro == '0':
                    nombre_dispo = input("Ingrese nombre del electrodoméstico: ").strip().capitalize()
                    while True:  # Bucle para pedir la potencia hasta que sea válida y no cause un error
                        try:
                            potencia = float(input(f"Potencia en watts para {nombre_dispo}...: "))
                            break  
                        except ValueError:
                            print("Error: Ingrese un número válido para la potencia.")
                else:
                    print("Opción inválida. Por favor, intente de nuevo.")
                    continue

                while True: # para pedir la hora usada del electrodomestico
                    try:
                        horas = float(input(f"\n Cuantas horas al dia uso {nombre_dispo} (0-24): "))

                        if 0 <= horas <= 24: # Para que el dato sea congruente
                            break
                        else:
                            print("Error: La hora debe de estar entre 0 y 24.")

                    except ValueError:
                        print("Error: Por favor, ingrese un valor numérico.")

                consu_dispo = potencia * horas  # Wh
                total_diario_wh += consu_dispo
                registros.append((nombre_dispo, potencia, horas, consu_dispo))
                print(f"...OK... Agregado: {nombre_dispo} consume {consu_dispo:.2f} Wh por día.")



            total_kwh_diario = total_diario_wh / 1000
            total_kwh_mensual = total_kwh_diario * 30
            emisiones_diarias = total_kwh_diario * emision_carbono
            emisiones_mensuales = total_kwh_mensual * emision_carbono
            fecha = datetime.date.today()
            excedido = total_kwh_diario > kwh_diario

            print("\n" + "-" * 40)
            print("RESULTADOS DEL DÍA")
            print("-" * 40)
            print(f"Fecha registrada: {fecha}")
            print(f"Consumo total diario:     {total_kwh_diario:.2f} kWh")
            print(f"Consumo mensual estimado: {total_kwh_mensual:.2f} kWh")
            print(f"Estado límite diario:     {'EXCEDIDO' if excedido else 'Dentro del límite'} ({kwh_diario:.1f} kWh)")

            print(f"\nEmisiones diarias de CO₂: {emisiones_diarias:.2f} kg")
            print(f"Equivalente a recorrer:   {total_kwh_diario * 2:.1f} km en automóvil")
            print(f"Días que necesitaría un árbol para absorber el CO₂: {emisiones_diarias / absorcion_diaria_arbol:.1f} días")

            guardar_registros(usuario, fecha, registros, total_kwh_diario, emisiones_diarias, excedido)

        elif opcion == "2":
            print("\nConsultando historial general...\n")
            consultar_historial(usuario)

        elif opcion == "3":
            print("\nConsultando detalle por electrodoméstico...\n")
            consultar_detalle(usuario)

        elif opcion == "4":
            print("\nGracias por utilizar el sistema. Hasta pronto.")
            break

        else:
            print("Opción inválida. Por favor, seleccione un número del 1 al 4.")


if __name__ == "__main__":
     main()


