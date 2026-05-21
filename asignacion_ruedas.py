from arbol import Nodo

# Precios por empresa y tipo de rueda (tabla correcta)
precios = {
    'Empresa1': {'T': 20, 'H': 30, 'V': 20, 'W': 40},
    'Empresa2': {'T': 50, 'H': 50, 'V': 40, 'W': 50},
    'Empresa3': {'T': 60, 'H': 55, 'V': 50, 'W': 60},
    'Empresa4': {'T': 100,'H': 80, 'V': 60, 'W': 70},
}

EMPRESAS = ['Empresa1', 'Empresa2', 'Empresa3', 'Empresa4']
TIPOS    = ['T', 'H', 'V', 'W']


def heuristica(estado, precios_base=None, empresas=None, tipos=None):
    precios_base = precios if precios_base is None else precios_base
    empresas = EMPRESAS if empresas is None else empresas
    tipos = TIPOS if tipos is None else tipos

    empresas_usadas = {e for e, _ in estado}
    tipos_cubiertos = {t for _, t in estado}
    pendientes  = [t for t in tipos if t not in tipos_cubiertos]
    disponibles = [e for e in empresas if e not in empresas_usadas]

    h = 0
    for tipo in pendientes:
        if not disponibles:
            break
        h += min(precios_base[e][tipo] for e in disponibles)
    return h


def formatear_estado(estado):
    if not estado:
        return 'estado inicial'
    return ' | '.join(f'{empresa}->{tipo}' for empresa, tipo in estado)


def buscar_solucion_A(estado_inicial, precios_base=None, empresas=None, tipos=None, registrar_pasos=False):
    precios_base = precios if precios_base is None else precios_base
    empresas = EMPRESAS if empresas is None else empresas
    tipos = TIPOS if tipos is None else tipos

    solucionado     = False
    nodos_visitados = []
    nodos_frontera  = []
    pasos = []

    nodo_inicial = Nodo(estado_inicial)
    nodo_inicial.set_costo(0)
    nodos_frontera.append(nodo_inicial)

    while (not solucionado) and len(nodos_frontera) != 0:
        nodos_frontera.sort(
            key=lambda x: x.get_costo() + heuristica(x.get_datos(), precios_base, empresas, tipos)
        )

        nodo = nodos_frontera.pop(0)
        nodos_visitados.append(nodo)

        estado = nodo.get_datos()
        h_nodo = heuristica(estado, precios_base, empresas, tipos)

        if registrar_pasos:
            pasos.append({
                'estado': estado,
                'descripcion': formatear_estado(estado),
                'g': nodo.get_costo(),
                'h': h_nodo,
                'f': nodo.get_costo() + h_nodo,
                'hijos': [],
            })

        if len(estado) == len(tipos):
            solucionado = True
            return (nodo, pasos) if registrar_pasos else nodo

        empresas_usadas = {e for e, _ in estado}
        tipos_cubiertos = {t for _, t in estado}
        pendientes  = [t for t in tipos if t not in tipos_cubiertos]
        disponibles = [e for e in empresas if e not in empresas_usadas]

        siguiente_tipo = pendientes[0]
        lista_hijos = []

        for empresa in disponibles:
            nuevo_estado = estado + ((empresa, siguiente_tipo),)
            hijo = Nodo(nuevo_estado)
            hijo.set_padre(nodo)
            costo_paso = precios_base[empresa][siguiente_tipo]
            hijo.set_costo(nodo.get_costo() + costo_paso)
            lista_hijos.append(hijo)

            if registrar_pasos:
                heuristica_hijo = heuristica(nuevo_estado, precios_base, empresas, tipos)
                pasos[-1]['hijos'].append({
                    'estado': nuevo_estado,
                    'descripcion': formatear_estado(nuevo_estado),
                    'g': hijo.get_costo(),
                    'h': heuristica_hijo,
                    'f': hijo.get_costo() + heuristica_hijo,
                })

            if not hijo.en_lista(nodos_visitados):
                if hijo.en_lista(nodos_frontera):
                    for n in nodos_frontera:
                        if n.igual(hijo) and n.get_costo() > hijo.get_costo():
                            nodos_frontera.remove(n)
                            nodos_frontera.append(hijo)
                else:
                    nodos_frontera.append(hijo)

        nodo.set_hijos(lista_hijos)

    return (None, pasos) if registrar_pasos else None


def imprimir_pasos(pasos):
    print("\nSeguimiento paso a paso de A*:")
    for indice, paso in enumerate(pasos, start=1):
        print(f"\nPaso {indice}: expandir {paso['descripcion']}")
        print(f"  g(n) = {paso['g']}")
        print(f"  h(n) = {paso['h']}")
        print(f"  f(n) = {paso['f']}")
        if paso['hijos']:
            print("  Hijos generados:")
            for hijo in paso['hijos']:
                empresa, tipo = hijo['estado'][-1]
                print(
                    f"    - {empresa} -> Tipo {tipo}: "
                    f"g={hijo['g']}, h={hijo['h']}, f={hijo['f']}"
                )


if __name__ == "__main__":
    estado_inicial = ()

    nodo_solucion, pasos = buscar_solucion_A(estado_inicial, registrar_pasos=True)

    if nodo_solucion is not None:
        imprimir_pasos(pasos)

        resultado = []
        nodo = nodo_solucion
        while nodo.get_padre() is not None:
            resultado.append(nodo.get_datos())
            nodo = nodo.get_padre()
        resultado.reverse()

        print("\nAsignacion optima encontrada:")
        asignacion = nodo_solucion.get_datos()
        for empresa, tipo in sorted(asignacion, key=lambda x: x[1]):
            print(f"  {empresa} -> Tipo {tipo}: ${precios[empresa][tipo]}")

        print(f"\nCosto total: ${nodo_solucion.get_costo()}")
    else:
        print("No se encontro solucion")
