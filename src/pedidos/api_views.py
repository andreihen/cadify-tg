from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.db import transaction
from django.db.models import Q, OuterRef, Subquery
from django.conf import settings
from pathlib import Path
import json
import re
from datetime import datetime
from decimal import Decimal
from .billing import parse_elementos, snapshot_cobranca, cobrar, sincronizar_itens, snapshot_itens
from .order_queries import OrderQuery, OrderPagination, daily_orders, query_orders
from .models import Pedido, Usuario, Anexo, Historico_Pedidos, Configuracao, DiaExcecao, Servico
from .serializers import PedidoSerializer, UsuarioSerializer, HistoricoPedidoSerializer, ConfiguracaoSerializer, DiaExcecaoSerializer, ServicoSerializer

GESTOR_ROLES = {'GESTOR', 'ADMIN'}
EDITABLE_STATUSES = {'PENDENTE', 'RETRABALHO_CLIENTE'}
CLINICAL_FILE_EXTENSIONS = {'.stl', '.ply', '.obj', '.zip', '.pdf', '.jpg', '.jpeg', '.png'}
DELIVERABLE_FILE_EXTENSIONS = {'.stl', '.ply', '.obj', '.zip', '.pdf'}


def is_gestor(user):
    return user.is_superuser or user.role in GESTOR_ROLES


def is_owner(pedido, user):
    return pedido.dentista_id == user.id


def is_assigned_operator(pedido, user):
    return user.role in {'OPERADOR','GESTOR','ADMIN'} and pedido.operador_id == user.id


def forbidden(message):
    return Response({'error': message}, status=status.HTTP_403_FORBIDDEN)


def invalid_transition(pedido, allowed_statuses):
    if pedido.status not in allowed_statuses:
        allowed = ', '.join(sorted(allowed_statuses))
        return Response(
            {'error': f'Ação incompatível com o status atual ({pedido.status}). Status aceitos: {allowed}.'},
            status=status.HTTP_409_CONFLICT,
        )
    return None


def validate_uploaded_file(uploaded_file, allowed_extensions):
    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in allowed_extensions:
        accepted = ', '.join(sorted(allowed_extensions))
        return f'Formato de arquivo não permitido. Formatos aceitos: {accepted}.'
    if uploaded_file.size > settings.MAX_UPLOAD_SIZE:
        max_mb = settings.MAX_UPLOAD_SIZE // (1024 * 1024)
        return f'O arquivo excede o limite de {max_mb} MB.'
    return None

def format_friendly_value(field, value):
    if value is None or str(value).strip() in ['', '{}', '[]', 'None']:
        return "Nenhum"
    
    if field == 'urgente':
        return "Sim" if value else "Não"
        
    if field == 'sexo':
        if value == 'M':
            return "Masculino"
        elif value == 'F':
            return "Feminino"
        return str(value)
        
    if field in ['elementos', 'dentes']:
        if isinstance(value, str):
            try:
                val_json = json.loads(value)
                if isinstance(val_json, dict) and val_json:
                    formatted = [f"Dente {tooth} ({srv})" for tooth, srv in val_json.items()]
                    return ", ".join(formatted)
            except Exception:
                pass
        return str(value)
        
    if field == 'componentes_implante':
        if isinstance(value, str):
            try:
                val_json = json.loads(value)
                if isinstance(val_json, list) and val_json:
                    items = []
                    for comp in val_json:
                        dentes = ", ".join(str(d) for d in comp.get('dentes', []))
                        modelo = str(comp.get('marcaModelo', '')).strip()
                        if dentes and modelo:
                            items.append(f"{modelo} (Dentes: {dentes})")
                        elif modelo:
                            items.append(modelo)
                        elif dentes:
                            items.append(f"Dentes: {dentes}")
                    if items:
                        return "; ".join(items)
            except Exception:
                pass
        return str(value)
        
    return str(value)

def compute_elements_diff(old_json_str, new_json_str):
    def parse_dict(val):
        if not val or not isinstance(val, str):
            return {}
        try:
            res = json.loads(val)
            return res if isinstance(res, dict) else {}
        except Exception:
            return {}

    def clean_srv(srv):
        if isinstance(srv, list):
            return ", ".join(str(x) for x in srv)
        if isinstance(srv, str):
            s = srv.strip()
            if s.startswith('[') and s.endswith(']'):
                try:
                    p = json.loads(s)
                    if isinstance(p, list):
                        return ", ".join(str(x) for x in p)
                except Exception:
                    pass
        return str(srv)

    old_dict = parse_dict(old_json_str)
    new_dict = parse_dict(new_json_str)

    diffs = []
    
    # Removed items
    for tooth, srv in old_dict.items():
        if tooth not in new_dict:
            diffs.append(f"- Dente {tooth}: {clean_srv(srv)}")

    # Added items
    for tooth, srv in new_dict.items():
        if tooth not in old_dict:
            diffs.append(f"+ Dente {tooth}: {clean_srv(srv)}")

    # Modified items
    for tooth, old_srv in old_dict.items():
        if tooth in new_dict and old_srv != new_dict[tooth]:
            c_old = clean_srv(old_srv)
            c_new = clean_srv(new_dict[tooth])
            if c_old != c_new:
                diffs.append(f"Dente {tooth}: {c_old} ➔ {c_new}")

    return diffs

def check_concurrency(pedido, request):
    """Controle otimista: a ação só prossegue se o cliente informar a versão lida e ela ainda for a atual.

    A versão é obrigatória. Sem ela, uma requisição feita fora da interface poderia sobrescrever
    uma alteração feita por outra pessoa desde a última leitura.
    """
    client_updated_at = request.data.get('updated_at')
    if not isinstance(client_updated_at, str) or not client_updated_at:
        return False
    try:
        client_time = parse_datetime(client_updated_at)
    except ValueError:
        return False
    return bool(client_time) and not timezone.is_naive(client_time) and pedido.updated_at == client_time

def registrar_historico(pedido, usuario, status_anterior, status_novo, motivo=None, detalhes_alteracao=None, anterior_operador=None):
    evento = Historico_Pedidos.objects.create(
        pedido=pedido,
        usuario=usuario,
        status_anterior=status_anterior,
        status_novo=status_novo,
        motivo_retrabalho=motivo,
        detalhes_alteracao=detalhes_alteracao
    )
    from .notifications import notificar
    notificar(evento, anterior_operador)
    return evento

def calcular_prazo_horas_uteis(start_dt, hours_to_add, inicio_h, fim_h):
    from datetime import timedelta
    
    current_dt = timezone.localtime(start_dt) if timezone.is_aware(start_dt) else timezone.make_aware(start_dt)
    
    def is_working_day(dt):
        from .models import DiaExcecao
        date_only = dt.date()
        exc = DiaExcecao.objects.filter(data=date_only).first()
        if exc is not None:
            return exc.trabalha
        return dt.weekday() < 5
        
    def adjust_to_business_hours(dt):
        while True:
            if not is_working_day(dt):
                dt = dt + timedelta(days=1)
                dt = dt.replace(hour=inicio_h.hour, minute=inicio_h.minute, second=0, microsecond=0)
                continue
            
            dt_time = dt.time()
            if dt_time < inicio_h:
                dt = dt.replace(hour=inicio_h.hour, minute=inicio_h.minute, second=0, microsecond=0)
                break
            elif dt_time >= fim_h:
                dt = dt + timedelta(days=1)
                dt = dt.replace(hour=inicio_h.hour, minute=inicio_h.minute, second=0, microsecond=0)
                continue
            else:
                break
        return dt

    current_dt = adjust_to_business_hours(current_dt)
    
    workday_seconds = (fim_h.hour * 3600 + fim_h.minute * 60) - (inicio_h.hour * 3600 + inicio_h.minute * 60)
    if workday_seconds <= 0:
        workday_seconds = 10 * 3600
        
    remaining_seconds = int(hours_to_add * 3600)
    
    while remaining_seconds > 0:
        current_dt = adjust_to_business_hours(current_dt)
        dt_end = current_dt.replace(hour=fim_h.hour, minute=fim_h.minute, second=0, microsecond=0)
        seconds_available_today = int((dt_end - current_dt).total_seconds())
        
        if seconds_available_today >= remaining_seconds:
            current_dt += timedelta(seconds=remaining_seconds)
            remaining_seconds = 0
        else:
            remaining_seconds -= seconds_available_today
            current_dt = current_dt + timedelta(days=1)
            current_dt = current_dt.replace(hour=inicio_h.hour, minute=inicio_h.minute, second=0, microsecond=0)
            
    return current_dt

from .interactions import InteractionMixin
from .production import ProductionMixin

class PedidoViewSet(ProductionMixin, InteractionMixin, viewsets.ModelViewSet):
    serializer_class = PedidoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def handle_exception(self, exc):
        from django.db import OperationalError
        if isinstance(exc,OperationalError) and 'locked' in str(exc).lower():
            return Response({'error':'Outra operação está em andamento. Atualize e tente novamente.'},status=409)
        return super().handle_exception(exc)

    def create(self, request, *args, **kwargs):
        from django.db import IntegrityError, OperationalError
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response({'error': 'A sequência foi atualizada por outra solicitação. Tente novamente.'}, status=409)
        except OperationalError as exc:
            if 'locked' not in str(exc).lower():
                raise
            return Response({'error': 'Outro pedido está sendo gravado. Tente novamente.'}, status=409)

    def get_queryset(self):
        user = self.request.user
        reasons = Historico_Pedidos.objects.filter(pedido_id=OuterRef('pk'), status_novo='RETRABALHO_CLIENTE').exclude(status_anterior='RETRABALHO_CLIENTE').order_by('-data_transicao', '-id')
        queryset = Pedido.objects.select_related('dentista', 'operador').prefetch_related('anexos__autor','itens','cancelamentos').annotate(motivo_cliente=Subquery(reasons.values('motivo_retrabalho')[:1]))
        if self.action in {'atribuir_operador', 'iniciar_producao', 'finalizar_caso', 'solicitar_retrabalho', 'solicitar_retrabalho_cliente', 'aprovar_caso', 'alternar_urgencia', 'cancelar_caso', 'satisfazer_solicitacao', 'decidir_cancelamento', 'remover_inicio', 'cancelar_gestor', 'comentar', 'upload_anexo', 'remover_anexo'}:
            queryset = queryset.select_for_update(of=('self',))
        if is_gestor(user):
            return queryset.order_by('-urgente', '-data_criacao')
        elif user.role == 'OPERADOR':
            return queryset.filter(operador=user).order_by('-urgente', '-data_criacao')
        else: # DENTISTA
            return queryset.filter(dentista=user).order_by('-urgente', '-data_criacao')

    @action(detail=False, methods=['get'])
    def consulta(self, request):
        query = OrderQuery(data=request.query_params)
        query.is_valid(raise_exception=True)
        base = self.get_queryset()
        moment = timezone.now()
        daily = daily_orders(base, moment)
        paginator = OrderPagination()
        page = paginator.paginate_queryset(query_orders(base, query.validated_data, moment), request, view=self)
        response = paginator.get_paginated_response(self.get_serializer(page, many=True).data)
        response.data['resumo'] = {
            'acompanhamento': daily.count(), 'todos': base.count(),
            'aguardando_cliente': base.filter(status='RETRABALHO_CLIENTE').count(),
            'respostas_urgentes': base.filter(status='RETRABALHO_CLIENTE', urgente=True).count(),
            'em_aprovacao': base.filter(status='EM_APROVACAO').count(),
            'producao':base.exclude(status__in=['FINALIZADO','CANCELADO','EM_APROVACAO','RETRABALHO_CLIENTE']).count(),
        }
        response.data['dentistas'] = list(base.order_by('dentista_id').values('dentista_id', 'dentista__first_name', 'dentista__username').distinct())
        return response

    @action(detail=False, methods=['post'])
    def orcamento(self, request):
        instance = None
        if request.query_params.get('pedido'):
            from django.shortcuts import get_object_or_404
            instance = get_object_or_404(self.get_queryset(), pk=request.query_params['pedido'])
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        base = snapshot_itens(serializer.validated_data['itens_solicitados'], instance.itens_cobranca if instance else None) if 'itens_solicitados' in serializer.validated_data else snapshot_cobranca(serializer.validated_data.get('elementos', '{}'))
        config = Configuracao.get_solo()
        horas = (config.fim_expediente.hour + config.fim_expediente.minute / 60) - (config.inicio_expediente.hour + config.inicio_expediente.minute / 60)
        agora = timezone.now()
        return Response({'normal': str(base['valor_total']) if base['valor_total'] is not None else None,
                         'prazo_normal': calcular_prazo_horas_uteis(agora, horas, config.inicio_expediente, config.fim_expediente)})

    @action(detail=True, methods=['get'])
    def baixar_entrega(self, request, pk=None):
        pedido = self.get_object()
        if request.user.role == 'DENTISTA' and pedido.status != 'FINALIZADO':
            return forbidden('Aguarde a liberação pelo gestor.')
        if not pedido.arquivo_entregavel:
            return Response({'error':'Arquivo indisponível.'}, status=404)
        from django.http import FileResponse
        return FileResponse(pedido.arquivo_entregavel.open('rb'), as_attachment=True, filename=Path(pedido.arquivo_entregavel.name).name)

    @action(detail=True, methods=['get'])
    def familia(self, request, pk=None):
        pedido = self.get_object()
        from django.db.models import Q
        raiz = pedido.raiz_id or pedido.pk
        return Response(self.get_serializer(self.get_queryset().filter(Q(pk=raiz) | Q(raiz_id=raiz)).order_by('sequencia'), many=True).data)

    @transaction.atomic
    def perform_create(self, serializer):
        if self.request.user.role != 'DENTISTA':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Apenas dentistas podem cadastrar pedidos.')
        config = Configuracao.get_solo()
        inicio_h = config.inicio_expediente
        fim_h = config.fim_expediente
        
        is_urgente = serializer.validated_data.get('urgente', False)
        horas_a_adicionar = (fim_h.hour + fim_h.minute / 60.0) - (inicio_h.hour + inicio_h.minute / 60.0)
        if horas_a_adicionar <= 0:
            horas_a_adicionar = 10.0

        prazo_calculado = calcular_prazo_horas_uteis(timezone.now(), horas_a_adicionar, inicio_h, fim_h)
        
        itens = serializer.validated_data.pop('itens_solicitados', None)
        cobranca = cobrar(snapshot_itens(itens) if itens else snapshot_cobranca(serializer.validated_data.get('elementos', '{}')), is_urgente)
        confirmado = serializer.validated_data.pop('valor_confirmado', None)
        if confirmado is not None and confirmado != cobranca['valor_base']:
            from rest_framework.exceptions import ValidationError
            raise ValidationError('O valor mudou. Revise o orçamento antes de confirmar.')
        origem = serializer.validated_data.get('origem')
        vinculo = {}
        if origem:
            raiz = Pedido.objects.select_for_update().get(pk=origem.raiz_id or origem.pk)
            from django.db.models import Max
            sequencia = (raiz.complementares.aggregate(n=Max('sequencia'))['n'] or 0) + 1
            vinculo = dict(raiz=raiz, sequencia=sequencia)
        pedido = serializer.save(dentista=self.request.user, status='PENDENTE', prazo_original=prazo_calculado, **cobranca, **vinculo)
        sincronizar_itens(pedido)
        
        # Build friendly initial creation snapshot
        snapshot_lines = [
            f"Paciente: {pedido.nome_paciente}",
            f"Sexo: {format_friendly_value('sexo', pedido.sexo)}",
            f"Tipo de Serviço: {pedido.tipo_servico}"
        ]
        if pedido.nome_doutor:
            snapshot_lines.append(f'Doutor: {pedido.nome_doutor}')
        if pedido.os_cliente:
            snapshot_lines.append(f'OS Cliente: {pedido.os_cliente}')
        if pedido.cor:
            snapshot_lines.append(f"Cor: {pedido.cor}")
            
        snapshot_lines.append(f"Urgente: {format_friendly_value('urgente', pedido.urgente)}")
        
        elem_str = format_friendly_value('elementos', pedido.elementos)
        if elem_str != "Nenhum":
            snapshot_lines.append(f"Elementos: {elem_str}")
        elif pedido.dentes:
            snapshot_lines.append(f"Dentes: {pedido.dentes}")
            
        comp_str = format_friendly_value('componentes_implante', pedido.componentes_implante)
        if comp_str != "Nenhum":
            snapshot_lines.append(f"Componentes de Implante: {comp_str}")
            
        if pedido.observacoes:
            snapshot_lines.append(f"Observações: {pedido.observacoes}")
            
        detalhes_criacao = "Estado Inicial no Cadastro:\n" + "\n".join([f"• {line}" for line in snapshot_lines])
        registrar_historico(pedido, self.request.user, None, 'PENDENTE', detalhes_alteracao=detalhes_criacao)

    @transaction.atomic
    def perform_update(self, serializer):
        pedido = self.get_queryset().select_for_update(of=('self',)).get(pk=serializer.instance.pk)
        serializer.instance = pedido
        if not (is_owner(pedido, self.request.user) or is_gestor(self.request.user)):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Apenas o dentista responsável ou um gestor pode editar o pedido.')
        # Mesma ordem das ações de transição: permissão, estado e, por fim, versão do registro.
        if pedido.status not in EDITABLE_STATUSES:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Apenas casos em status Pendente ou Retrabalho ao Cliente podem ser alterados.")
        if not check_concurrency(pedido, self.request):
            from rest_framework.exceptions import APIException
            from rest_framework import status
            class ConcurrencyConflict(APIException):
                status_code = status.HTTP_409_CONFLICT
                default_detail = 'Este caso foi modificado por outro usuário.'
            raise ConcurrencyConflict()

        # Detect changes before saving
        alteracoes = []

        # 1. Compute granular diffs for elementos (service additions, removals, modifications)
        old_elem_str = getattr(pedido, 'elementos', '{}')
        new_elem_str = serializer.validated_data.get('elementos', old_elem_str)
        elem_diffs = compute_elements_diff(old_elem_str, new_elem_str)
        alteracoes.extend(elem_diffs)

        # 2. Check other fields
        other_fields = [
            ('os_cliente', 'OS Cliente'),
            ('nome_paciente', 'Nome do Paciente'),
            ('sexo', 'Sexo'),
            ('tipo_servico', 'Tipo de Serviço'),
            ('cor', 'Cor'),
            ('urgente', 'Urgência'),
            ('nome_doutor', 'Nome do doutor'),
            ('componentes_implante', 'Componentes de Implante'),
            ('observacoes', 'Observações')
        ]

        for field, label in other_fields:
            old_val = getattr(pedido, field)
            new_val = serializer.validated_data.get(field, old_val)

            if field == 'urgente':
                if old_val != new_val:
                    alteracoes.append("Urgência: Sim" if new_val else "Urgência: Não")
            elif field == 'sexo':
                if old_val != new_val:
                    old_str = "Masculino" if old_val == 'M' else "Feminino" if old_val == 'F' else str(old_val)
                    new_str = "Masculino" if new_val == 'M' else "Feminino" if new_val == 'F' else str(new_val)
                    alteracoes.append(f"Sexo: {old_str} ➔ {new_str}")
            elif field == 'componentes_implante':
                old_comp = format_friendly_value('componentes_implante', old_val)
                new_comp = format_friendly_value('componentes_implante', new_val)
                if old_comp != new_comp:
                    if old_comp == "Nenhum":
                        alteracoes.append(f"+ Componente Implante: {new_comp}")
                    elif new_comp == "Nenhum":
                        alteracoes.append(f"- Componente Implante: {old_comp}")
                    else:
                        alteracoes.append(f"Componente Implante: {old_comp} ➔ {new_comp}")
            else:
                old_str = format_friendly_value(field, old_val).strip()
                new_str = format_friendly_value(field, new_val).strip()
                if old_str != new_str and not (old_str == "Nenhum" and new_str == "Nenhum"):
                    if old_str == "Nenhum":
                        alteracoes.append(f"{label}: {new_str}")
                    elif new_str == "Nenhum":
                        alteracoes.append(f"{label}: [removido]")
                    else:
                        alteracoes.append(f"{label}: {old_str} ➔ {new_str}")

        status_anterior = pedido.status
        status_novo = status_anterior

        # Recalculate delivery deadline as if submitted right now
        config = Configuracao.get_solo()
        inicio_h = config.inicio_expediente
        fim_h = config.fim_expediente
        
        is_urgente = serializer.validated_data.get('urgente', pedido.urgente)
        horas_a_adicionar = (fim_h.hour + fim_h.minute / 60.0) - (inicio_h.hour + inicio_h.minute / 60.0)
        if horas_a_adicionar <= 0:
            horas_a_adicionar = 10.0

        novo_prazo = calcular_prazo_horas_uteis(timezone.now(), horas_a_adicionar, inicio_h, fim_h)

        itens = serializer.validated_data.pop('itens_solicitados', None)
        cobranca = snapshot_itens(itens, pedido.itens_cobranca) if itens else {}
        if not itens and parse_elementos(new_elem_str) != parse_elementos(old_elem_str):
            cobranca = snapshot_cobranca(new_elem_str, pedido.itens_cobranca)
            alteracoes.append('Valor da solicitação atualizado conforme os serviços e quantidades.')
        if cobranca:
            cobranca = cobrar(cobranca, is_urgente)

        confirmado = serializer.validated_data.pop('valor_confirmado', None)
        base_atual = cobranca.get('valor_base', pedido.valor_base)
        if confirmado is not None and confirmado != base_atual:
            from rest_framework.exceptions import ValidationError
            raise ValidationError('O valor mudou. Revise o orçamento.')
        pedido = serializer.save(status=status_novo, prazo_ajustado=pedido.prazo_ajustado if status_anterior=='RETRABALHO_CLIENTE' else novo_prazo, **cobranca)
        sincronizar_itens(pedido)
        
        detalhes = "Edições realizadas:\n" + "\n".join([f"• {alt}" for alt in alteracoes]) if alteracoes else "Nenhuma alteração nos dados cadastrais."
        motivo = "Caso atualizado/corrigido pelo cliente" if status_anterior != status_novo else None
        
        registrar_historico(pedido, self.request.user, status_anterior, status_novo, motivo=motivo, detalhes_alteracao=detalhes)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def atribuir_operador(self, request, pk=None):
        pedido = self.get_object()
        if not is_gestor(request.user):
            return forbidden('Apenas gestores podem atribuir operadores.')
        transition_error = invalid_transition(
            pedido,
            {'PENDENTE', 'INICIADO', 'RETRABALHO_OPERADOR', 'RETRABALHO_CLIENTE', 'EM_APROVACAO'},
        )
        if transition_error:
            return transition_error
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado desde a sua última leitura.'}, status=status.HTTP_409_CONFLICT)
            
        operador_id = request.data.get('operador_id')
        if not operador_id:
             return Response({'error': 'Operador não informado.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            if isinstance(operador_id, (list, dict, bool)):
                raise TypeError
            operador_id = int(operador_id)
        except (TypeError, ValueError):
            return Response({'error': 'O identificador do operador deve ser um número inteiro.'}, status=status.HTTP_400_BAD_REQUEST)
        
        operador = Usuario.objects.filter(
            id=operador_id,
            role__in=['OPERADOR','GESTOR','ADMIN'],
            is_active=True,
            esta_arquivado=False,
        ).first()
        if not operador:
            return Response({'error': 'Operador ativo não encontrado.'}, status=status.HTTP_400_BAD_REQUEST)
        status_anterior = pedido.status
        anterior_operador=pedido.operador_id
        pedido.operador = operador
        pedido.save()
        registrar_historico(
            pedido,
            request.user,
            status_anterior,
            pedido.status,
            detalhes_alteracao=f'Operador atribuído: {operador.first_name or operador.username}.', anterior_operador=anterior_operador,
        )
        return Response({'status': 'Atribuído ao operador', 'updated_at': pedido.updated_at})

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def atribuir_lote(self, request):
        if not is_gestor(request.user):
            return forbidden('Apenas gestores podem distribuir pedidos em lote.')
        operador_id = request.data.get('operador_id')
        itens = request.data.get('pedidos')
        if type(operador_id) is not int or not isinstance(itens, list) or not 1 <= len(itens) <= 100:
            return Response({'error': 'Informe um operador e de 1 a 100 pedidos.'}, status=400)
        operador = Usuario.objects.filter(pk=operador_id, role__in=['OPERADOR','GESTOR','ADMIN'], is_active=True, esta_arquivado=False).first()
        if not operador:
            return Response({'error': 'Operador ativo não encontrado.'}, status=400)
        versoes = {}
        for item in itens:
            if not isinstance(item, dict) or type(item.get('id')) is not int or not isinstance(item.get('updated_at'), str):
                return Response({'error': 'Cada pedido deve conter ID e versão de leitura.'}, status=400)
            try:
                versao = parse_datetime(item['updated_at'])
            except (ValueError, TypeError):
                versao = None
            if versao is None or timezone.is_naive(versao) or item['id'] in versoes:
                return Response({'error': 'Versão inválida ou pedido duplicado.'}, status=400)
            versoes[item['id']] = versao
        pedidos = list(Pedido.objects.select_for_update().filter(pk__in=versoes).order_by('id'))
        if len(pedidos) != len(versoes):
            return Response({'error': 'Um dos pedidos não foi encontrado. Nenhuma atribuição realizada.'}, status=404)
        for pedido in pedidos:
            if pedido.status != 'PENDENTE' or pedido.updated_at != versoes[pedido.id]:
                return Response({'error': f'OS #{pedido.id} mudou ou não está pendente. Atualize a fila e selecione novamente. Nenhuma atribuição realizada.'}, status=409)
        for pedido in pedidos:
            anterior_operador=pedido.operador_id
            pedido.operador = operador
            pedido.save()
            registrar_historico(pedido, request.user, pedido.status, pedido.status,
                                detalhes_alteracao=f'Operador atribuído em lote: {operador.first_name or operador.username}.',anterior_operador=anterior_operador)
        return Response({'quantidade': len(pedidos), 'status': 'Pedidos atribuídos com sucesso.'})

    @action(detail=False, methods=['get'])
    def financeiro(self, request):
        if not (is_gestor(request.user) or request.user.role == 'DENTISTA'):
            return forbidden('O financeiro está disponível para dentistas e gestores.')
        mes = request.query_params.get('mes', timezone.localdate().strftime('%Y-%m'))
        if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', mes):
            return Response({'error': 'Informe o mês no formato AAAA-MM.'}, status=400)
        ano, numero_mes = map(int, mes.split('-'))
        if not 1 <= ano <= 9998:
            return Response({'error': 'Ano fora do intervalo permitido.'}, status=400)
        inicio = timezone.make_aware(datetime(ano, numero_mes, 1))
        fim = timezone.make_aware(datetime(ano + (numero_mes == 12), numero_mes % 12 + 1, 1))
        pedidos = self.get_queryset().filter(status='FINALIZADO', data_conclusao__gte=inicio, data_conclusao__lt=fim).order_by('data_conclusao', 'id')
        dados = self.get_serializer(pedidos, many=True).data
        total = sum((Decimal(p['valor_total']) for p in dados if p['valor_total'] is not None), Decimal('0.00'))
        return Response({'mes': mes, 'total': str(total), 'quantidade': len(dados),
                         'sem_valor': sum(p['valor_total'] is None for p in dados), 'pedidos': dados})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def iniciar_producao(self, request, pk=None):
        pedido = self.get_object()
        if not (is_assigned_operator(pedido, request.user) or is_gestor(request.user)):
            return forbidden('Apenas o operador atribuído ou um gestor pode iniciar a produção.')
        if not pedido.operador:
            return Response({'error': 'Atribua um operador antes de iniciar a produção.'}, status=status.HTTP_400_BAD_REQUEST)
        transition_error = invalid_transition(pedido, {'PENDENTE', 'RETRABALHO_OPERADOR'})
        if transition_error:
            return transition_error
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado desde a sua última leitura.'}, status=status.HTTP_409_CONFLICT)
            
        status_anterior = pedido.status
        pedido.status = 'INICIADO'
        pedido.data_inicio = timezone.now()
        pedido.data_finalizacao = None
        pedido.save()
        registrar_historico(pedido, request.user, status_anterior, 'INICIADO')
        return Response({
            'status': 'Produção iniciada',
            'id': pedido.id,
            'novo_status': pedido.status,
            'operador_nome': pedido.operador.first_name or pedido.operador.username if pedido.operador else None,
            'updated_at': pedido.updated_at
        })

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def finalizar_caso(self, request, pk=None):
        pedido = self.get_object()
        if not (is_assigned_operator(pedido, request.user) or is_gestor(request.user)):
            return forbidden('Apenas o operador atribuído ou um gestor pode entregar o caso.')
        transition_error = invalid_transition(pedido, {'INICIADO', 'RETRABALHO_OPERADOR'})
        if transition_error:
            return transition_error
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado.'}, status=status.HTTP_409_CONFLICT)
            
        ids = request.data.get('arquivos_entrega', [])
        if isinstance(ids,str):
            try: ids=json.loads(ids)
            except ValueError: ids=None
        if not isinstance(ids,list) or len(ids)>100 or any(type(i) is not int for i in ids) or len(set(ids))!=len(ids):
            return Response({'error':'Selecione arquivos válidos para a entrega.'},status=400)
        escolhidos = list(pedido.anexos.filter(pk__in=ids,origem='EQUIPE',retirado_em=None))
        if len(escolhidos)!=len(ids):
            return Response({'error':'Um dos arquivos selecionados não está disponível.'},status=409)
        arquivo = request.FILES.get('arquivo_entregavel')
        if arquivo and arquivo.size > settings.MAX_UPLOAD_SIZE:
            return Response({'error':'Arquivo excede o limite de tamanho.'},status=400)
        if not arquivo and not escolhidos:
            return Response({'error':'Selecione pelo menos um arquivo de entrega.'},status=400)
        pedido.anexos.filter(entrega=True).update(entrega=False)
        if arquivo:
            novo=Anexo.objects.create(pedido=pedido,arquivo=arquivo,origem='EQUIPE',autor=request.user,tamanho=arquivo.size,entrega=True,descricao='Entrega da produção')
            escolhidos.append(novo)
        pedido.anexos.filter(pk__in=[a.pk for a in escolhidos]).update(entrega=True)
        status_anterior = pedido.status
        pedido.arquivo_entregavel = escolhidos[0].arquivo.name
        pedido.status = 'EM_APROVACAO'
        pedido.data_finalizacao = timezone.now()
        pedido.data_conclusao = None
        pedido.save()
        registrar_historico(pedido, request.user, status_anterior, 'EM_APROVACAO', detalhes_alteracao='Arquivos enviados para aprovação: '+', '.join(f'{a.pk} · {Path(a.arquivo.name).name}' for a in escolhidos))
        return Response({'status': 'Caso enviado para aprovação'})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def solicitar_retrabalho(self, request, pk=None):
        pedido = self.get_object()
        if not (is_owner(pedido, request.user) or is_gestor(request.user)):
            return forbidden('Apenas o dentista responsável ou um gestor pode solicitar ajuste ao operador.')
        transition_error = invalid_transition(pedido, {'FINALIZADO'} if is_owner(pedido, request.user) and not is_gestor(request.user) else {'EM_APROVACAO', 'FINALIZADO'})
        if transition_error:
            return transition_error
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado.'}, status=status.HTTP_409_CONFLICT)
            
        motivo = request.data.get('motivo_retrabalho')
        if not motivo:
            return Response({'error': 'Motivo do retrabalho é obrigatório.'}, status=status.HTTP_400_BAD_REQUEST)
            
        status_anterior = pedido.status
        pedido.status = 'RETRABALHO_OPERADOR'
        pedido.save()
        registrar_historico(pedido, request.user, status_anterior, 'RETRABALHO_OPERADOR', motivo)
        return Response({'status': 'Retrabalho solicitado ao operador'})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def solicitar_retrabalho_cliente(self, request, pk=None):
        pedido = self.get_object()
        if not (is_assigned_operator(pedido, request.user) or is_gestor(request.user)):
            return forbidden('Apenas o operador atribuído ou um gestor pode solicitar correção ao cliente.')
        transition_error = invalid_transition(pedido, {'PENDENTE', 'INICIADO', 'RETRABALHO_OPERADOR'})
        if transition_error:
            return transition_error
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado.'}, status=status.HTTP_409_CONFLICT)
            
        motivo = request.data.get('motivo_retrabalho')
        if not motivo:
            return Response({'error': 'Motivo do retrabalho é obrigatório.'}, status=status.HTTP_400_BAD_REQUEST)
            
        status_anterior = pedido.status
        pedido.status = 'RETRABALHO_CLIENTE'
        pedido.save()
        registrar_historico(pedido, request.user, status_anterior, 'RETRABALHO_CLIENTE', motivo)
        return Response({'status': 'Retrabalho solicitado ao cliente'})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def satisfazer_solicitacao(self, request, pk=None):
        pedido = self.get_object()
        if not (is_owner(pedido, request.user) or is_gestor(request.user)):
            return forbidden('Apenas o cliente responsável ou um gestor pode atender esta solicitação.')
        transition_error = invalid_transition(pedido, {'RETRABALHO_CLIENTE'})
        if transition_error:
            return transition_error
        resposta = request.data.get('resposta')
        if not isinstance(resposta, str) or not resposta.strip() or len(resposta) > 4000:
            return Response({'error': 'Informe a resposta ao laboratório, com até 4000 caracteres.'}, status=400)
        if not request.data.get('updated_at'):
            return Response({'error': 'Atualize o pedido antes de responder.'}, status=400)
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado. Atualize antes de responder.'}, status=409)
        config = Configuracao.get_solo()
        horas = (config.fim_expediente.hour + config.fim_expediente.minute / 60) - (config.inicio_expediente.hour + config.inicio_expediente.minute / 60)
        pedido.status = 'PENDENTE'
        pedido.prazo_ajustado = calcular_prazo_horas_uteis(timezone.now(), horas if horas > 0 else 10, config.inicio_expediente, config.fim_expediente)
        pedido.save()
        registrar_historico(pedido, request.user, 'RETRABALHO_CLIENTE', 'PENDENTE', detalhes_alteracao=f'Solicitação atendida pelo cliente:\n{resposta.strip()}')
        return Response(self.get_serializer(self.get_queryset().get(pk=pedido.pk)).data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def aprovar_caso(self, request, pk=None):
        pedido = self.get_object()
        if not is_gestor(request.user):
            return forbidden('Apenas o gestor pode aprovar e liberar o caso.')
        transition_error = invalid_transition(pedido, {'EM_APROVACAO'})
        if transition_error:
            return transition_error
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado.'}, status=status.HTTP_409_CONFLICT)
            
        if pedido.cancelamentos.filter(estado='PENDENTE').exists():
            return Response({'error':'Decida a solicitação de cancelamento antes de liberar a entrega.'},status=409)
        if not pedido.arquivo_entregavel and not pedido.anexos.filter(entrega=True,retirado_em=None).exists():
            return Response({'error':'Não há arquivo de entrega ativo. Solicite retrabalho para uma nova entrega.'},status=409)
        status_anterior = pedido.status
        pedido.status = 'FINALIZADO'
        pedido.data_conclusao = timezone.now()
        pedido.save()
        registrar_historico(pedido, request.user, status_anterior, 'FINALIZADO')
        return Response({'status': 'Caso aprovado'})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def upload_anexo(self, request, pk=None):
        return self.gravar_anexo(request, pk)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def remover_anexo(self, request, pk=None):
        return self.retirar_anexo(request, pk)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def alternar_urgencia(self, request, pk=None):
        pedido = self.get_object()
        if not (is_owner(pedido, request.user) or is_gestor(request.user)):
            return forbidden('Apenas o dentista responsável ou um gestor pode alterar a urgência.')
        transition_error = invalid_transition(pedido, EDITABLE_STATUSES)
        if transition_error:
            return transition_error
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado.'}, status=status.HTTP_409_CONFLICT)
        
        
        pedido.urgente = not pedido.urgente

        pedido.save()
        status_atual = pedido.status
        acao = "Urgência ativada" if pedido.urgente else "Urgência desativada"
        registrar_historico(pedido, request.user, status_atual, status_atual, motivo=acao)
        return Response({'status': acao, 'urgente': pedido.urgente, 'updated_at': pedido.updated_at})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def cancelar_caso(self, request, pk=None):
        pedido = self.get_object()
        if not check_concurrency(pedido, request):
            return Response({'error': 'Este caso foi modificado.'}, status=status.HTTP_409_CONFLICT)
            
        # Apenas o dentista proprietário, gestores ou superusers podem cancelar o caso
        if not (is_owner(pedido, request.user) or is_gestor(request.user)):
            return Response({'error': 'Você não tem permissão para cancelar este caso.'}, status=status.HTTP_403_FORBIDDEN)
            
        if pedido.status in ['FINALIZADO', 'CANCELADO']:
            return Response({'error': 'Casos finalizados ou já cancelados não podem ser cancelados.'}, status=status.HTTP_400_BAD_REQUEST)
            
        from .models import SolicitacaoCancelamento
        motivo = request.data.get('motivo')
        if not isinstance(motivo,str) or not motivo.strip() or len(motivo)>2000:
            return Response({'error':'Informe o motivo do cancelamento (até 2000 caracteres).'},status=400)
        if not request.data.get('updated_at'):
            return Response({'error':'Atualize o pedido antes de solicitar.'},status=409)
        if pedido.cancelamentos.filter(estado='PENDENTE').exists():
            return Response({'error':'Já existe uma solicitação aguardando o gestor.'},status=409)
        solicitacao = SolicitacaoCancelamento.objects.create(pedido=pedido,solicitante=request.user,motivo=motivo.strip())
        pedido.save()
        registrar_historico(pedido,request.user,pedido.status,pedido.status,detalhes_alteracao='Cancelamento: solicitado. '+motivo.strip())
        return Response({'status':'Solicitação enviada ao gestor. O serviço ainda não foi cancelado.', 'solicitacao':solicitacao.pk})

    @action(detail=False, methods=['get', 'post'], url_path='configuracao')
    def gerenciar_configuracao(self, request):
        config = Configuracao.get_solo()
        if request.method == 'POST':
            if not is_gestor(request.user):
                return Response({'error': 'Apenas gestores podem alterar as configurações.'}, status=status.HTTP_403_FORBIDDEN)
                
            serializer = ConfiguracaoSerializer(config, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ConfiguracaoSerializer(config)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def historico(self, request, pk=None):
        pedido = self.get_object()
        if request.user.role == 'DENTISTA' and not is_gestor(request.user):
            return forbidden('Auditoria disponível somente para operação e gestão.')
        historico = Historico_Pedidos.objects.filter(pedido=pedido)
        serializer = HistoricoPedidoSerializer(historico, many=True)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        return Response(
            {'error': 'Pedidos não são excluídos. Utilize a ação de cancelamento para preservar a auditoria.'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

class UsuarioViewSet(viewsets.ModelViewSet):
    serializer_class = UsuarioSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if is_gestor(user):
            return Usuario.objects.all().order_by('username')
        return Usuario.objects.filter(id=user.id)

    def check_gestor_permission(self):
        user = self.request.user
        if not is_gestor(user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Apenas gestores ou administradores podem gerenciar usuários.")

    def create(self, request, *args, **kwargs):
        self.check_gestor_permission()
        if request.data.get('role') == 'ADMIN' and not request.user.is_superuser:
            return forbidden('Apenas um administrador geral pode criar outro administrador geral.')
        return super().create(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def me(self, request):
        return Response(self.get_serializer(request.user).data)

    def perform_update(self, serializer):
        user = self.request.user
        instance = self.get_object()
        if instance.id != user.id:
            self.check_gestor_permission()
        if instance.is_superuser and instance.id != user.id and not user.is_superuser:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Apenas um administrador geral pode alterar outro administrador geral.')
        
        # Garantir que usuários comuns não alterem campos administrativos do seu próprio perfil
        if not is_gestor(user):
            for field in ['role', 'is_active', 'cadastro_confirmado', 'esta_arquivado', 'is_superuser', 'username']:
                serializer.validated_data.pop(field, None)
        elif instance.id == user.id and serializer.validated_data.get('is_active') is False:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Não é possível desativar o próprio usuário por esta operação.')
                
        super().perform_update(serializer)

    @action(detail=True, methods=['post'])
    def alternar_confirmacao(self, request, pk=None):
        """Gestor confirma ou retira a confirmação do cadastro (por exemplo, após conferir o CRO do dentista)."""
        self.check_gestor_permission()
        usuario = self.get_object()
        if usuario.is_superuser and not request.user.is_superuser:
            return forbidden('Apenas um administrador geral pode alterar outro administrador geral.')
        usuario.cadastro_confirmado = not usuario.cadastro_confirmado
        usuario.save(update_fields=['cadastro_confirmado'])
        return Response(self.get_serializer(usuario).data)

    def perform_destroy(self, instance):
        self.check_gestor_permission()
        if instance.id == self.request.user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Não é possível desativar o próprio usuário por esta operação.')
        if instance.is_superuser and not self.request.user.is_superuser:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Apenas um administrador geral pode desativar outro administrador geral.')
        instance.is_active = False
        instance.esta_arquivado = True
        instance.save(update_fields=['is_active', 'esta_arquivado'])

class DiaExcecaoViewSet(viewsets.ModelViewSet):
    serializer_class = DiaExcecaoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return DiaExcecao.objects.all().order_by('data')

    def perform_create(self, serializer):
        if not is_gestor(self.request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Apenas gestores podem alterar o calendário de exceções.")
        serializer.save()

    def perform_update(self, serializer):
        if not is_gestor(self.request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Apenas gestores podem alterar o calendário de exceções.")
        serializer.save()

    def perform_destroy(self, instance):
        if not is_gestor(self.request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Apenas gestores podem alterar o calendário de exceções.")
        instance.delete()

class ServicoViewSet(viewsets.ModelViewSet):
    serializer_class = ServicoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        ativo = self.request.query_params.get('ativo', None)
        queryset = Servico.objects.all().order_by('nome')
        if ativo is not None:
            is_ativo = ativo.lower() == 'true'
            queryset = queryset.filter(ativo=is_ativo)
        if self.action in {'update', 'partial_update', 'destroy'}:
            queryset = queryset.select_for_update()
        return queryset

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    def check_gestor_permission(self):
        user = self.request.user
        if not is_gestor(user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Apenas gestores ou administradores podem gerenciar serviços.")

    def perform_create(self, serializer):
        self.check_gestor_permission()
        serializer.save()

    def perform_update(self, serializer):
        self.check_gestor_permission()
        serializer.save()

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        self.check_gestor_permission()
        servico = self.get_object()
        if servico.ativo:
            return Response(
                {'detail': 'Inative o serviço antes de excluí-lo.'},
                status=status.HTTP_409_CONFLICT,
            )
        self.perform_destroy(servico)
        return Response(status=status.HTTP_204_NO_CONTENT)
