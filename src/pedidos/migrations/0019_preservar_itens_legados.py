import json
from django.db import migrations


def migrar(apps, schema_editor):
    Pedido=apps.get_model('pedidos','Pedido')
    Item=apps.get_model('pedidos','ItemPedido')
    for pedido in Pedido.objects.all().iterator():
        try: mapa=json.loads(pedido.elementos)
        except (ValueError,TypeError): mapa={}
        for item in pedido.itens_cobranca or []:
            dentes=[str(d) for d,nomes in mapa.items() if item['servico'] in ([nomes] if isinstance(nomes,str) else nomes)]
            tipo=item['tipo']
            alvos=[] if tipo=='BOCA' else sorted({'SUPERIOR' if int(d)//10 in (1,2) else 'INFERIOR' for d in dentes}) if tipo=='ARCADA' else sorted(dentes,key=int)
            Item.objects.create(pedido=pedido,servico=item['servico'],abrangencia=tipo,alvos=alvos,quantidade=item['quantidade'],valor_unitario=item.get('valor_unitario'))


class Migration(migrations.Migration):
    dependencies=[('pedidos','0018_itempedido_pedido_fator_urgencia_and_more')]
    operations=[migrations.RunPython(migrar,migrations.RunPython.noop)]
