from django.db import migrations


def preserve(apps, schema_editor):
    Pedido=apps.get_model('pedidos','Pedido')
    Anexo=apps.get_model('pedidos','Anexo')
    Prefs=apps.get_model('pedidos','PreferenciasNotificacao')
    roles={'DENTISTA':['ajuste_cliente','inicio','finalizacao','cancelamento'], 'OPERADOR':['atribuicao','retirada','resposta','retrabalho','cancelamento'], 'GESTOR':['novo','aprovacao','resposta','retrabalho','pedido_cancelamento','atribuicao','retirada','cancelamento']}
    for pedido in Pedido.objects.exclude(arquivo_entregavel='').exclude(arquivo_entregavel=None).iterator():
        Anexo.objects.get_or_create(pedido=pedido,arquivo=pedido.arquivo_entregavel,origem='EQUIPE',defaults={'entrega':True,'descricao':'Entrega anterior preservada'})
    for prefs in Prefs.objects.select_related('usuario').iterator():
        role='GESTOR' if prefs.usuario.is_superuser or prefs.usuario.role=='ADMIN' else prefs.usuario.role
        prefs.eventos={key:('NENHUMA' if not getattr(prefs,key,True) else 'URGENTES' if prefs.somente_urgentes else 'TODAS') for key in roles[role]}
        prefs.save(update_fields=['eventos'])


class Migration(migrations.Migration):
    dependencies=[('pedidos','0021_anexo_autor_anexo_entrega_anexo_motivo_retirada_and_more')]
    operations=[migrations.RunPython(preserve,migrations.RunPython.noop)]
