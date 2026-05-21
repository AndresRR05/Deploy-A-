import copy

from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from asignacion_ruedas import EMPRESAS, TIPOS, buscar_solucion_A, precios as PRECIOS_DEFECTO


def _normalizar_precios(post_data):
    precios = {}
    for empresa in EMPRESAS:
        precios[empresa] = {}
        for tipo in TIPOS:
            campo = f'precio_{empresa}_{tipo}'
            valor = post_data.get(campo, '').strip()
            if not valor:
                raise ValueError(f'Falta el valor para {empresa} - {tipo}.')
            try:
                numero = int(valor)
            except ValueError as exc:
                raise ValueError(f'El valor de {empresa} - {tipo} debe ser un numero entero.') from exc
            if numero <= 0:
                raise ValueError(f'El valor de {empresa} - {tipo} debe ser mayor que cero.')
            precios[empresa][tipo] = numero
    return precios


def _precios_para_contexto(precios_actuales):
    return [
        {
            'empresa': empresa,
            'valores': [
                {'tipo': tipo, 'valor': precios_actuales[empresa][tipo]}
                for tipo in TIPOS
            ],
        }
        for empresa in EMPRESAS
    ]


def _describir_asignacion(nodo_solucion, precios_actuales):
    asignacion = []
    for empresa, tipo in sorted(nodo_solucion.get_datos(), key=lambda item: item[1]):
        asignacion.append({
            'empresa': empresa,
            'tipo': tipo,
            'precio': precios_actuales[empresa][tipo],
        })
    return asignacion


@require_http_methods(['GET', 'POST'])
def inicio(request):
    precios_actuales = copy.deepcopy(PRECIOS_DEFECTO)
    error = None
    resultado = None

    if request.method == 'POST':
        try:
            precios_actuales = _normalizar_precios(request.POST)
            nodo_solucion = buscar_solucion_A(
                (),
                precios_base=precios_actuales,
            )
            if nodo_solucion is None:
                error = 'No se encontro una solucion valida con la tabla proporcionada.'
            else:
                resultado = {
                    'asignacion': _describir_asignacion(nodo_solucion, precios_actuales),
                    'costo_total': nodo_solucion.get_costo(),
                    'profundidad': len(nodo_solucion.get_datos()),
                }
        except ValueError as exc:
            error = str(exc)

    contexto = {
        'empresas': EMPRESAS,
        'tipos': TIPOS,
        'precios': _precios_para_contexto(precios_actuales),
        'resultado': resultado,
        'error': error,
        'titulo': 'Asignación de Ruedas con A*',
    }
    return render(request, 'index.html', contexto)