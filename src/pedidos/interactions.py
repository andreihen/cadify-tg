from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notificacao, PreferenciasNotificacao, SolicitacaoCancelamento


class PreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = PreferenciasNotificacao
        fields = ['ajuste_cliente','inicio','aprovacao','finalizacao','cancelamento','somente_urgentes']


class InteractionMixin:
    @action(detail=False, methods=['get','patch'])
    def preferencias_notificacoes(self, request):
        from .notifications import event_modes, allowed_events, LABELS
        prefs, _ = PreferenciasNotificacao.objects.get_or_create(usuario=request.user)
        if request.method=='PATCH':
            modes=request.data.get('eventos')
            if modes is not None:
                if not isinstance(modes,dict) or any(key not in allowed_events(request.user) or value not in ['NENHUMA','TODAS','URGENTES'] for key,value in modes.items()):
                    raise serializers.ValidationError('Evento ou preferência inválida para o perfil.')
                prefs.eventos={**event_modes(prefs),**modes}
                prefs.save()
            else:
                serializer=PreferenceSerializer(prefs,data=request.data,partial=True)
                serializer.is_valid(raise_exception=True);serializer.save()
                prefs.eventos={};prefs.save()
        return Response(dict(PreferenceSerializer(prefs).data,eventos=event_modes(prefs),rotulos={k:LABELS[k] for k in allowed_events(request.user)}))

    @action(detail=False, methods=['get','post'])
    def notificacoes(self, request):
        class PageSerializer(serializers.Serializer):
            pagina = serializers.IntegerField(min_value=1, default=1)
        page = PageSerializer(data=request.query_params)
        page.is_valid(raise_exception=True)
        number = page.validated_data['pagina']
        from django.db.models import Q
        qs = Notificacao.objects.filter(usuario=request.user).filter(Q(pedido__in=self.get_queryset())|Q(tipo='retirada'))
        if request.method == 'POST':
            class ReadSerializer(serializers.Serializer):
                id = serializers.IntegerField(min_value=1,required=False)
                todas = serializers.BooleanField(default=False)
            data = ReadSerializer(data=request.data)
            data.is_valid(raise_exception=True)
            if data.validated_data['todas']:
                cutoff=timezone.now()
                qs.filter(lido_em=None,criado_em__lte=cutoff).update(lido_em=cutoff)
            elif data.validated_data.get('id'):
                if not qs.filter(pk=data.validated_data['id']).exists():
                    return Response({'error':'Notificação indisponível.'},status=404)
                qs.filter(pk=data.validated_data['id'],lido_em=None).update(lido_em=timezone.now())
            else: raise serializers.ValidationError('Informe uma notificação ou todas.')
        return Response({'pagina':number, 'mais':qs.count()>number*50, 'nao_lidas':qs.filter(lido_em=None).count(), 'resultados':[
            dict(id=n.id,pedido=n.pedido_id,codigo=n.pedido.codigo,mensagem=n.mensagem,criado_em=n.criado_em,lido_em=n.lido_em,acesso=n.tipo!='retirada')
            for n in qs.select_related('pedido').order_by('-criado_em','-id')[(number-1)*50:number*50]]})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def decidir_cancelamento(self, request, pk=None):
        from .api_views import is_gestor, check_concurrency, registrar_historico
        pedido = self.get_object()
        if not is_gestor(request.user):
            return Response({'error':'Somente o gestor decide o cancelamento.'},status=403)
        if not request.data.get('updated_at') or not check_concurrency(pedido,request):
            return Response({'error':'Atualize o pedido antes de decidir.'},status=409)
        class DecisionSerializer(serializers.Serializer):
            solicitacao = serializers.IntegerField(min_value=1)
            aceitar = serializers.BooleanField(required=True)
            justificativa = serializers.CharField(max_length=2000,allow_blank=False)
        data = DecisionSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        values = data.validated_data
        solicitacao = pedido.cancelamentos.select_for_update().filter(pk=values['solicitacao'],estado='PENDENTE').first()
        if not solicitacao or pedido.status in {'FINALIZADO','CANCELADO'}:
            return Response({'error':'Solicitação já decidida ou pedido concluído. Atualize os dados.'},status=409)
        anterior = pedido.status
        solicitacao.estado = 'ACEITO' if values['aceitar'] else 'RECUSADO'
        solicitacao.justificativa = values['justificativa']
        solicitacao.decisor = request.user
        solicitacao.decidido_em = timezone.now()
        solicitacao.save()
        if values['aceitar']:
            pedido.status = 'CANCELADO'
        pedido.save()
        registrar_historico(pedido,request.user,anterior,pedido.status,detalhes_alteracao=f'Cancelamento: {solicitacao.estado}. {solicitacao.justificativa}')
        return Response({'status':solicitacao.estado})
