from django.db import migrations


def backfill(apps,schema_editor):
    Pedido=apps.get_model('pedidos','Pedido')
    Historico=apps.get_model('pedidos','Historico_Pedidos')
    for pedido in Pedido.objects.all().iterator():
        inicio=None
        fim=None
        for evento in Historico.objects.filter(pedido=pedido).order_by('data_transicao','id').iterator():
            if evento.status_novo==evento.status_anterior:
                continue
            if evento.status_novo=='INICIADO':
                inicio=evento.data_transicao
                fim=None
            elif evento.status_novo=='EM_APROVACAO':
                fim=evento.data_transicao
            elif evento.status_anterior=='INICIADO' and evento.status_novo=='PENDENTE':
                inicio=None
                fim=None
        Pedido.objects.filter(pk=pedido.pk).update(data_inicio=inicio,data_finalizacao=fim)


class Migration(migrations.Migration):
    dependencies=[('pedidos','0024_pedido_dentes_sem_implante')]
    operations=[migrations.RunPython(backfill,migrations.RunPython.noop)]
