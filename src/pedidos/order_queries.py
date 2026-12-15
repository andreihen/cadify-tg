"""Consulta paginada sem alterar o contrato da listagem operacional existente."""
from datetime import datetime, time, timedelta

from django.db.models import Q
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework import serializers
from rest_framework.fields import empty
from rest_framework.pagination import PageNumberPagination

from .models import Pedido


class QueryBooleanField(serializers.BooleanField):
    # QueryDict não representa checkboxes: parâmetro ausente significa não filtrar.
    default_empty_html = empty


class OrderQuery(serializers.Serializer):
    escopo = serializers.ChoiceField(choices=['acompanhamento', 'todos', 'producao'], default='acompanhamento')
    busca = serializers.CharField(required=False, allow_blank=True, max_length=200)
    paciente = serializers.CharField(required=False, allow_blank=True, max_length=100)
    os = serializers.RegexField(r'^\d+(?:-\d+)?$', required=False, max_length=40)
    os_cliente = serializers.CharField(required=False, allow_blank=True, max_length=100)
    dentista = serializers.IntegerField(required=False, min_value=1)
    operador = serializers.IntegerField(required=False, min_value=1)
    sem_operador = QueryBooleanField(required=False)
    doutor = serializers.CharField(required=False, max_length=150)
    situacao = serializers.ChoiceField(choices=['TODOS', 'ATIVOS', 'RETRABALHOS'] + [s[0] for s in Pedido.STATUS_CHOICES], default='TODOS')
    urgente = QueryBooleanField(required=False)
    retrabalho = QueryBooleanField(required=False)
    aguardando_cliente = QueryBooleanField(required=False)
    solicitado_de = serializers.DateField(required=False)
    solicitado_ate = serializers.DateField(required=False)
    concluido_de = serializers.DateField(required=False)
    concluido_ate = serializers.DateField(required=False)
    entrega_de = serializers.DateField(required=False)
    entrega_ate = serializers.DateField(required=False)
    ordenacao = serializers.ChoiceField(choices=['os_desc','os_asc','entrega_asc','entrega_desc','solicitacao_desc','solicitacao_asc','conclusao_desc','conclusao_asc','valor_asc','valor_desc','prioridade_asc','prioridade_desc','situacao_asc','situacao_desc'], default='os_desc')
    pagina = serializers.IntegerField(min_value=1, default=1)

    def validate(self, attrs):
        if attrs.get('sem_operador') and attrs.get('operador'):
            raise serializers.ValidationError('Selecione sem processador ou um processador específico, não ambos.')
        for prefix in ['solicitado', 'concluido', 'entrega']:
            start, end = attrs.get(f'{prefix}_de'), attrs.get(f'{prefix}_ate')
            if start and end and start > end:
                raise serializers.ValidationError({f'{prefix}_ate': 'A data final deve ser igual ou posterior à inicial.'})
        return attrs


class OrderPagination(PageNumberPagination):
    page_size = 20
    page_query_param = 'pagina'


def daily_orders(queryset, now=None):
    cutoff = (now or timezone.now()) - timedelta(days=7)
    return queryset.filter(
        ~Q(status__in=['FINALIZADO', 'CANCELADO']) |
        Q(status='FINALIZADO', data_conclusao__gt=cutoff)
    )


def query_orders(base, data, now=None):
    queryset = daily_orders(base, now) if data['escopo'] == 'acompanhamento' else base
    if data['escopo']=='producao':
        queryset=queryset.exclude(status__in=['FINALIZADO','CANCELADO','EM_APROVACAO','RETRABALHO_CLIENTE'])
    if 'sem_operador' in data:
        queryset=queryset.filter(operador__isnull=data['sem_operador'])
    queryset = queryset.annotate(familia_id=Coalesce('raiz_id', 'id'), entrega_prevista=Coalesce('prazo_ajustado', 'prazo_original'))
    for parameter, field in [('dentista', 'dentista_id'),('operador','operador_id')]:
        if parameter in data:
            queryset = queryset.filter(**{field: data[parameter]})
    if data.get('os'):
        code = data['os'].split('-')
        queryset = queryset.filter(raiz_id=int(code[0]), sequencia=int(code[1])) if len(code)==2 else queryset.filter(pk=int(code[0]))
    for parameter, field in [('os_cliente', 'os_cliente'), ('paciente', 'nome_paciente'),('doutor','nome_doutor')]:
        if data.get(parameter):
            queryset = queryset.filter(**{f'{field}__icontains': data[parameter]})
    if data.get('busca'):
        term = data['busca']
        condition = Q(nome_doutor__icontains=term) | Q(nome_paciente__icontains=term) | Q(os_cliente__icontains=term) | Q(tipo_servico__icontains=term) | Q(dentista__first_name__icontains=term) | Q(dentista__username__icontains=term)
        if term.isascii() and term.isdigit() and len(term) <= 18:
            condition |= Q(pk=int(term))
        if '-' in term and all(p.isascii() and p.isdigit() and len(p)<=18 for p in term.split('-')) and len(term.split('-'))==2:
            root,seq=term.split('-'); condition |= Q(raiz_id=int(root),sequencia=int(seq))
        queryset = queryset.filter(condition)
    state = data['situacao']
    if state == 'ATIVOS':
        queryset = queryset.exclude(status__in=['FINALIZADO', 'CANCELADO'])
    elif state == 'RETRABALHOS':
        queryset = queryset.filter(status__in=['RETRABALHO_CLIENTE', 'RETRABALHO_OPERADOR'])
    elif state != 'TODOS':
        queryset = queryset.filter(status=state)
    if 'urgente' in data:
        queryset = queryset.filter(urgente=data['urgente'])
    for parameter, states in [('retrabalho', ['RETRABALHO_CLIENTE', 'RETRABALHO_OPERADOR']), ('aguardando_cliente', ['RETRABALHO_CLIENTE'])]:
        if parameter in data:
            queryset = queryset.filter(status__in=states) if data[parameter] else queryset.exclude(status__in=states)
    for prefix, field in [('solicitado', 'data_criacao'), ('concluido', 'data_conclusao'), ('entrega', 'entrega_prevista')]:
        if data.get(f'{prefix}_de'):
            start = timezone.make_aware(datetime.combine(data[f'{prefix}_de'], time.min))
            queryset = queryset.filter(**{f'{field}__gte': start})
        if data.get(f'{prefix}_ate'):
            end_date = data[f'{prefix}_ate']
            if end_date.year == 9999 and end_date.month == 12 and end_date.day == 31:
                raise serializers.ValidationError({f'{prefix}_ate': 'Data final fora do intervalo permitido.'})
            end = timezone.make_aware(datetime.combine(end_date + timedelta(days=1), time.min))
            queryset = queryset.filter(**{f'{field}__lt': end})
    from django.db.models import F, Case, When, Value, IntegerField
    queryset=queryset.annotate(prioridade=Case(When(status='RETRABALHO_CLIENTE',then=Value(0)),When(status='RETRABALHO_OPERADOR',then=Value(1)),When(status='PENDENTE',then=Value(2)),When(status='INICIADO',then=Value(3)),When(status='EM_APROVACAO',then=Value(4)),When(status='FINALIZADO',then=Value(5)),default=Value(6),output_field=IntegerField()))
    field,direction=data['ordenacao'].rsplit('_',1)
    if field=='os': return queryset.order_by(*(['familia_id','sequencia','id'] if direction=='asc' else ['-familia_id','-sequencia','-id']))
    fields={'entrega':'entrega_prevista','solicitacao':'data_criacao','conclusao':'data_conclusao','valor':'valor_total','situacao':'prioridade','prioridade':'urgente'}
    expression=F(fields[field])
    ordering=expression.asc(nulls_last=True) if direction=='asc' else expression.desc(nulls_last=True)
    return queryset.order_by(ordering, 'prioridade', 'id')
