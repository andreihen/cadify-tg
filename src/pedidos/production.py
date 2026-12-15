from pathlib import Path
from django.conf import settings
from django.db import transaction
from django.http import FileResponse
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Anexo, Usuario


class ProductionMixin:
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def cancelar_gestor(self, request, pk=None):
        from .api_views import is_gestor, check_concurrency, registrar_historico
        from .models import SolicitacaoCancelamento
        pedido=self.get_object()
        if not is_gestor(request.user):
            return Response({'error':'Somente o gestor pode cancelar diretamente.'},status=403)
        if pedido.status in {'FINALIZADO','CANCELADO'} or not request.data.get('updated_at') or not check_concurrency(pedido,request):
            return Response({'error':'Atualize o pedido. Cancelamento indisponível neste estado.'},status=409)
        motivo=serializers.CharField(max_length=2000).run_validation(request.data.get('motivo'))
        anterior=pedido.status
        solicitacao=pedido.cancelamentos.filter(estado='PENDENTE').first()
        if solicitacao is None:
            solicitacao=SolicitacaoCancelamento(pedido=pedido,solicitante=request.user,motivo=motivo)
        solicitacao.estado='ACEITO'
        solicitacao.decisor=request.user
        solicitacao.decidido_em=timezone.now()
        solicitacao.justificativa=motivo
        solicitacao.save()
        pedido.status='CANCELADO'
        pedido.save()
        registrar_historico(pedido,request.user,anterior,'CANCELADO',detalhes_alteracao=f'Cancelamento: ACEITO pelo gestor. {motivo}')
        return Response({'status':'ID cancelada pelo gestor.'})

    @action(detail=False, methods=['get'])
    def processadores(self, request):
        from .api_views import is_gestor
        if not is_gestor(request.user):
            return Response([], status=403)
        return Response(list(Usuario.objects.filter(role__in=['OPERADOR','GESTOR','ADMIN'],is_active=True,esta_arquivado=False).order_by('first_name','username').values('id','first_name','username','role')))

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def remover_inicio(self, request, pk=None):
        from .api_views import is_gestor, check_concurrency, registrar_historico
        pedido = self.get_object()
        if not is_gestor(request.user):
            return Response({'error':'Somente o gestor pode remover o início.'},status=403)
        if pedido.status != 'INICIADO' or not request.data.get('updated_at') or not check_concurrency(pedido,request):
            return Response({'error':'O pedido mudou ou não está iniciado. Atualize a tela.'},status=409)
        motivo = serializers.CharField(max_length=2000).run_validation(request.data.get('motivo'))
        pedido.status = 'PENDENTE'
        pedido.data_inicio = None
        pedido.data_finalizacao = None
        pedido.save()
        registrar_historico(pedido,request.user,'INICIADO','PENDENTE',detalhes_alteracao=f'Início removido: {motivo}')
        return Response({'status':'Início removido; arquivos e responsável preservados.'})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def comentar(self, request, pk=None):
        from .api_views import is_gestor, is_assigned_operator, registrar_historico
        pedido = self.get_object()
        if not (is_gestor(request.user) or is_assigned_operator(pedido,request.user)):
            return Response({'error':'Comentários são internos à equipe responsável.'},status=403)
        texto = serializers.CharField(max_length=4000).run_validation(request.data.get('texto'))
        registrar_historico(pedido,request.user,pedido.status,pedido.status,detalhes_alteracao=f'Comentário interno: {texto}')
        return Response({'status':'Comentário registrado.'})

    def gravar_anexo(self, request, pk=None):
        from .api_views import is_gestor, is_assigned_operator, is_owner, registrar_historico, check_concurrency
        pedido = self.get_object()
        interno = is_gestor(request.user) or is_assigned_operator(pedido,request.user)
        if not (interno or is_owner(pedido,request.user)):
            return Response({'error':'Envio não autorizado.'},status=403)
        if pedido.status in {'FINALIZADO','CANCELADO'} or (not interno and pedido.status not in {'PENDENTE','RETRABALHO_CLIENTE'}):
            return Response({'error':'Envio indisponível no estado atual.'},status=409)
        if interno and (not request.data.get('updated_at') or not check_concurrency(pedido,request)):
            return Response({'error':'Atualize o pedido antes de enviar.'},status=409)
        arquivo = request.FILES.get('arquivo')
        if not arquivo or not arquivo.name or arquivo.size > settings.MAX_UPLOAD_SIZE:
            return Response({'error':'Selecione um arquivo dentro do limite de tamanho.'},status=400)
        if not interno:
            from .api_views import validate_uploaded_file, CLINICAL_FILE_EXTENSIONS
            error=validate_uploaded_file(arquivo,CLINICAL_FILE_EXTENSIONS)
            if error:return Response({'error':error},status=400)
        anexo = Anexo.objects.create(pedido=pedido,arquivo=arquivo,descricao=str(request.data.get('descricao','Arquivo'))[:100],origem='EQUIPE' if interno else 'CLIENTE',autor=request.user,tamanho=arquivo.size)
        pedido.save()
        registrar_historico(pedido,request.user,pedido.status,pedido.status,detalhes_alteracao=f'Arquivo {anexo.origem.lower()} incluído: {Path(arquivo.name).name} ({arquivo.size} bytes).')
        return Response({'id':anexo.pk,'status':'Arquivo enviado.','updated_at':pedido.updated_at})

    def retirar_anexo(self, request, pk=None):
        from .api_views import is_gestor, is_assigned_operator, is_owner, registrar_historico, check_concurrency
        pedido = self.get_object()
        interno = is_gestor(request.user) or is_assigned_operator(pedido,request.user)
        if not (interno or is_owner(pedido,request.user)):
            return Response({'error':'Retirada não autorizada.'},status=403)
        if pedido.status in {'FINALIZADO','CANCELADO'} or (not interno and pedido.status not in {'PENDENTE','RETRABALHO_CLIENTE'}):
            return Response({'error':'Não é permitido retirar arquivos neste estado.'},status=403)
        if interno and (not request.data.get('updated_at') or not check_concurrency(pedido,request)):
            return Response({'error':'Atualize o pedido antes de retirar.'},status=409)
        anexo_id = serializers.IntegerField(min_value=1).run_validation(request.data.get('anexo_id'))
        anexo = pedido.anexos.select_for_update().filter(pk=anexo_id,retirado_em=None).first()
        if not anexo or (not interno and anexo.origem!='CLIENTE'):
            return Response({'error':'Arquivo indisponível.'},status=404)
        motivo = serializers.CharField(max_length=2000).run_validation(request.data.get('motivo','Retirado pelo cliente') if not interno else request.data.get('motivo'))
        anexo.retirado_em = timezone.now()
        anexo.retirado_por = request.user
        anexo.motivo_retirada = motivo
        anexo.save()
        if pedido.arquivo_entregavel and pedido.arquivo_entregavel.name == anexo.arquivo.name:
            proximo=pedido.anexos.filter(entrega=True,retirado_em=None).order_by('id').first()
            pedido.arquivo_entregavel = proximo.arquivo.name if proximo else None
        pedido.save()
        registrar_historico(pedido,request.user,pedido.status,pedido.status,detalhes_alteracao=f'Arquivo retirado: {Path(anexo.arquivo.name).name}. Origem: {anexo.origem}. Motivo: {motivo}')
        return Response({'status':'Arquivo retirado com registro preservado.','updated_at':pedido.updated_at})

    @action(detail=True, methods=['get'], url_path=r'arquivos/(?P<arquivo_id>\d+)')
    def baixar_arquivo(self, request, pk=None, arquivo_id=None):
        pedido = self.get_object()
        arquivo = pedido.anexos.filter(pk=arquivo_id,retirado_em=None).first()
        if not arquivo or not arquivo_visivel(request.user, pedido, arquivo):
            return Response({'error':'Arquivo indisponível.'},status=404)
        try:
            stream = arquivo.arquivo.open('rb')
        except FileNotFoundError:
            return Response({'error':'Arquivo não encontrado no armazenamento.'},status=404)
        return FileResponse(stream, as_attachment=True, filename=Path(arquivo.arquivo.name).name, content_type='application/octet-stream')

    @action(detail=True, methods=['get'])
    def download_zip(self, request, pk=None):
        """Baixa num único ZIP todos os arquivos da OS que o usuário pode ver.

        Segue a mesma regra do download individual: arquivos retirados ficam de fora e o cliente
        só recebe arquivos da equipe que sejam entrega de um caso já finalizado.
        """
        import tempfile, zipfile
        pedido = self.get_object()
        visiveis = [a for a in pedido.anexos.filter(retirado_em=None).order_by('id') if arquivo_visivel(request.user, pedido, a)]
        arquivo_zip = tempfile.SpooledTemporaryFile(max_size=50 * 1024 * 1024)
        usados, incluidos = set(), 0
        with zipfile.ZipFile(arquivo_zip, 'w', zipfile.ZIP_DEFLATED) as destino:
            for anexo in visiveis:
                pasta = 'entregas' if anexo.entrega else ('cliente' if anexo.origem == 'CLIENTE' else 'equipe')
                nome = f'{pasta}/{Path(anexo.arquivo.name).name}'
                if nome in usados:
                    nome = f'{pasta}/{anexo.id}_{Path(anexo.arquivo.name).name}'
                try:
                    with anexo.arquivo.open('rb') as origem:
                        with destino.open(nome, 'w') as saida:
                            for bloco in iter(lambda: origem.read(1024 * 1024), b''):
                                saida.write(bloco)
                except FileNotFoundError:
                    continue
                usados.add(nome)
                incluidos += 1
        if not incluidos:
            arquivo_zip.close()
            return Response({'error': 'Nenhum arquivo disponível para download.'}, status=404)
        arquivo_zip.seek(0)
        # O nome do ZIP usa só o número da OS, sem dados do paciente.
        return FileResponse(arquivo_zip, as_attachment=True, filename=f'OS_{pedido.id}_arquivos.zip', content_type='application/zip')


def arquivo_visivel(user, pedido, anexo):
    """Regra única de visibilidade de arquivos: o cliente não vê arquivos da equipe, exceto a entrega de um caso finalizado."""
    from .api_views import is_gestor
    if user.role == 'DENTISTA' and not is_gestor(user):
        return anexo.origem == 'CLIENTE' or (anexo.entrega and pedido.status == 'FINALIZADO')
    return True
