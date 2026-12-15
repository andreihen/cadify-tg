"""Valores por elemento, arcada ou boca, preservados no pedido."""
import json
from decimal import Decimal

from .models import Servico


def parse_elementos(value):
    try:
        parsed = json.loads(value) if isinstance(value, str) else value
        return parsed if isinstance(parsed, dict) else {}
    except (ValueError, TypeError):
        return {}


def snapshot_cobranca(elementos, itens_anteriores=None):
    elementos = parse_elementos(elementos)
    grupos = {}
    for dente, nomes in elementos.items():
        for nome in set([nomes] if isinstance(nomes, str) else nomes):
            grupos.setdefault(nome, set()).add(str(dente))
    catalogo = {s.nome: s for s in Servico.objects.filter(nome__in=grupos, ativo=True)}
    anteriores = {item['servico']: item for item in (itens_anteriores or []) if item.get('valor_unitario') is not None}
    itens = []
    total = Decimal('0.00')
    completo = True
    for nome, dentes in sorted(grupos.items()):
        anterior = anteriores.get(nome)
        servico = catalogo.get(nome)
        tipo = anterior['tipo'] if anterior else servico.tipo if servico else 'ELEMENTO'
        valor = Decimal(anterior['valor_unitario']) if anterior else servico.valor if servico else None
        if tipo == 'BOCA':
            quantidade = 1
        elif tipo == 'ARCADA':
            quantidade = len({'superior' if int(d) // 10 in (1, 2) else 'inferior' for d in dentes})
        else:
            quantidade = len(dentes)
        subtotal = valor * quantidade if valor is not None else None
        completo = completo and subtotal is not None
        if subtotal is not None:
            total += subtotal
        itens.append({'servico': nome, 'tipo': tipo, 'quantidade': quantidade,
                      'valor_unitario': str(valor) if valor is not None else None,
                      'subtotal': str(subtotal) if subtotal is not None else None})
    return {'valor_total': total if completo and itens else None, 'itens_cobranca': itens}


def itens_do_legado(elementos, snapshot):
    mapa = parse_elementos(elementos)
    result = []
    for item in snapshot:
        dentes = sorted([str(d) for d, nomes in mapa.items() if item['servico'] in ([nomes] if isinstance(nomes, str) else nomes)], key=int)
        alvos = item.get('alvos') if 'alvos' in item else [] if item['tipo'] == 'BOCA' else sorted({'SUPERIOR' if int(d)//10 in (1, 2) else 'INFERIOR' for d in dentes}) if item['tipo'] == 'ARCADA' else dentes
        result.append(dict(servico=item['servico'], abrangencia=item['tipo'], alvos=alvos, quantidade=item['quantidade'], valor_unitario=item['valor_unitario']))
    return result


def sincronizar_itens(pedido):
    from .models import ItemPedido
    pedido.itens.all().delete()
    ItemPedido.objects.bulk_create([ItemPedido(pedido=pedido, **item) for item in itens_do_legado(pedido.elementos, pedido.itens_cobranca)])


def cobrar(snapshot, urgente):
    base = snapshot['valor_total']
    fator = 1
    return dict(snapshot, valor_base=base, fator_urgencia=fator, valor_total=base*fator if base is not None else None)


def snapshot_itens(itens, anteriores=None):
    from rest_framework.exceptions import ValidationError
    catalogo = {s.nome:s for s in Servico.objects.filter(ativo=True)}
    antigos = {i['servico']:i for i in (anteriores or [])}
    linhas=[]; total=Decimal('0.00')
    vistos=set()
    for i in itens:
        nome=i.get('servico'); servico=catalogo.get(nome); antigo=antigos.get(nome)
        if not servico and not antigo: raise ValidationError({'itens_solicitados':'Serviço indisponível.'})
        tipo=antigo['tipo'] if antigo else servico.tipo
        alvos=i.get('alvos',[])
        if not isinstance(alvos,list) or any(not isinstance(a,str) for a in alvos): raise ValidationError('Alvos inválidos.')
        if tipo=='BOCA': alvos=[]
        elif not alvos or any(a not in (['SUPERIOR','INFERIOR'] if tipo=='ARCADA' else [str(q*10+t) for q in range(1,5) for t in range(1,9)]) for a in alvos): raise ValidationError('Selecione os elementos ou a arcada.')
        if nome in vistos: raise ValidationError('Agrupe os alvos do mesmo serviço em um item.')
        vistos.add(nome); alvos=sorted(set(alvos)); quantidade=1 if tipo=='BOCA' else len(alvos)
        valor=Decimal(antigo['valor_unitario']) if antigo and antigo.get('valor_unitario') is not None else servico.valor if servico else None
        subtotal=valor*quantidade if valor is not None else None
        if subtotal is None: raise ValidationError('Confira o valor do serviço antes de salvar.')
        total+=subtotal
        linhas.append(dict(servico=nome,tipo=tipo,quantidade=quantidade,valor_unitario=str(valor),subtotal=str(subtotal),alvos=alvos))
    return dict(valor_total=total,itens_cobranca=linhas)
