from .models import Notificacao, PreferenciasNotificacao, Usuario

LABELS = {'ajuste_cliente':'Ajuste ou informação solicitada','inicio':'Início da produção','finalizacao':'Entrega aprovada e liberada','cancelamento':'Cancelamento da ID pelo gestor','novo':'Nova solicitação','aprovacao':'Produção aguardando aprovação','resposta':'Resposta do cliente','retrabalho':'Retrabalho ao operador','pedido_cancelamento':'Pedido de cancelamento','atribuicao':'Atribuição ou reatribuição','retirada':'Retirada da sua responsabilidade'}
ROLE_EVENTS = {'DENTISTA':['ajuste_cliente','inicio','finalizacao','cancelamento'],'OPERADOR':['atribuicao','retirada','resposta','retrabalho','cancelamento'],'GESTOR':['novo','aprovacao','resposta','retrabalho','pedido_cancelamento','atribuicao','retirada','cancelamento']}


def allowed_events(user):
    return ROLE_EVENTS['GESTOR' if user.is_superuser or user.role=='ADMIN' else user.role]


def event_modes(prefs):
    result={}
    for key in allowed_events(prefs.usuario):
        fallback='TODAS' if getattr(prefs,key,True) else 'NENHUMA'
        if fallback=='TODAS' and prefs.somente_urgentes: fallback='URGENTES'
        result[key]=prefs.eventos.get(key,fallback)
    return result


def notificar(evento, anterior_operador=None):
    pedido=evento.pedido
    managers=set(Usuario.objects.filter(is_active=True,role__in=['GESTOR','ADMIN']).values_list('id',flat=True))
    managers.update(Usuario.objects.filter(is_active=True,is_superuser=True).values_list('id',flat=True))
    owner={pedido.dentista_id}
    assigned={pedido.operador_id} if pedido.operador_id else set()
    details=evento.detalhes_alteracao or ''
    deliveries=[]
    if evento.status_novo!=evento.status_anterior:
        state=evento.status_novo
        if not evento.status_anterior: deliveries=[('novo',managers,'Nova solicitação de serviço.')]
        elif state=='RETRABALHO_CLIENTE': deliveries=[('ajuste_cliente',owner,'O laboratório solicitou uma informação ou ajuste.')]
        elif state=='INICIADO': deliveries=[('inicio',owner,'A produção foi iniciada.')]
        elif state=='EM_APROVACAO': deliveries=[('aprovacao',managers,'Produção finalizada. Revise e libere a entrega.')]
        elif state=='FINALIZADO': deliveries=[('finalizacao',owner,'Entrega aprovada pelo gestor e liberada.')]
        elif state=='RETRABALHO_OPERADOR': deliveries=[('retrabalho',assigned|managers,'Retrabalho solicitado para esta ID.')]
        elif state=='PENDENTE' and evento.status_anterior=='RETRABALHO_CLIENTE': deliveries=[('resposta',assigned|managers,'O cliente respondeu à solicitação. O caso voltou à fila.')]
        elif state=='CANCELADO': deliveries=[('cancelamento',owner|assigned,'ID cancelada pelo gestor.')]
    elif details.startswith('Operador atribuído'):
        if anterior_operador != pedido.operador_id:
            deliveries=[('atribuicao',assigned,'Esta ID foi atribuída à sua fila.')]
            if anterior_operador: deliveries.append(('retirada',{anterior_operador},'Esta ID foi retirada da sua fila.'))
    elif details.startswith('Cancelamento: solicitado'):
        deliveries=[('pedido_cancelamento',managers,'O cliente solicitou cancelamento desta ID.')]
    for tipo, recipients, message in deliveries:
        for user in Usuario.objects.filter(pk__in=recipients,is_active=True):
            if user.pk==evento.usuario_id or tipo not in allowed_events(user): continue
            prefs,_=PreferenciasNotificacao.objects.get_or_create(usuario=user)
            mode=event_modes(prefs)[tipo]
            if mode=='NENHUMA' or (mode=='URGENTES' and not pedido.urgente): continue
            Notificacao.objects.get_or_create(usuario=user,evento=evento,defaults={'pedido':pedido,'tipo':tipo,'mensagem':message})
