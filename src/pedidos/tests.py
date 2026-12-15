import json
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
from decimal import Decimal
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from .api_views import calcular_prazo_horas_uteis
from .models import Historico_Pedidos, Pedido, Usuario, Servico, DiaExcecao


PEDIDO_PAYLOAD = {
    'nome_paciente': 'Paciente de Teste',
    'idade_paciente':42,
    'sexo': 'F',
    'dentes': 'texto ignorado',
    'elementos': json.dumps({'11': ['Coroa Total Zircônia']}),
    'tipo_servico': 'Coroa Total Zircônia',
    'observacoes': 'Caso criado pelo teste de fluxo.',
    'urgente': False,
}


class PedidoModelTest(TestCase):
    def test_criar_pedido_com_sucesso(self):
        dentista = Usuario.objects.create_user(
            username='doutor_teste',
            password='SenhaForte123',
            role='DENTISTA',
            cro='12345-SP',
        )
        pedido = Pedido.objects.create(
            dentista=dentista,
            nome_paciente='Teste da Silva',
            tipo_servico='Coroa',
            dentes='11',
            status='PENDENTE',
        )

        self.assertIsNotNone(pedido.id)
        self.assertEqual(pedido.status, 'PENDENTE')


class PrazoUtilTest(TestCase):
    def test_prazo_respeita_fim_de_semana_no_fuso_do_projeto(self):
        inicio = datetime(2026, 9, 25, 17, 0, tzinfo=ZoneInfo('America/Sao_Paulo'))

        prazo = calcular_prazo_horas_uteis(inicio, 3, time(8, 0), time(18, 0))

        esperado = datetime(2026, 9, 28, 10, 0, tzinfo=ZoneInfo('America/Sao_Paulo'))
        self.assertEqual(prazo.astimezone(ZoneInfo('America/Sao_Paulo')), esperado)


class PedidoApiFlowTest(APITestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._storage_override = override_settings(
            STORAGES={
                'default': {'BACKEND': 'django.core.files.storage.memory.InMemoryStorage'},
                'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
            }
        )
        cls._storage_override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._storage_override.disable()
        super().tearDownClass()

    def setUp(self):
        self.dentista = Usuario.objects.create_user(
            username='dentista', password='SenhaForte123', role='DENTISTA', cro='12345-SP'
        )
        self.outro_dentista = Usuario.objects.create_user(
            username='outro_dentista', password='SenhaForte123', role='DENTISTA', cro='54321-SP'
        )
        self.operador = Usuario.objects.create_user(
            username='operador', password='SenhaForte123', role='OPERADOR'
        )
        self.outro_operador = Usuario.objects.create_user(
            username='outro_operador', password='SenhaForte123', role='OPERADOR'
        )
        self.gestor = Usuario.objects.create_user(
            username='gestor', password='SenhaForte123', role='GESTOR'
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def create_order(self):
        self.authenticate(self.dentista)
        response = self.client.post('/api/pedidos/', PEDIDO_PAYLOAD, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        return Pedido.objects.get(pk=response.data['id'])

    def version(self, pedido):
        pedido.refresh_from_db()
        return pedido.updated_at.isoformat().replace('+00:00', 'Z')

    def test_fluxo_principal_completo_e_auditado(self):
        pedido = self.create_order()
        self.assertEqual(pedido.dentes, '11')
        self.assertEqual(Historico_Pedidos.objects.filter(pedido=pedido).count(), 1)

        self.authenticate(self.operador)
        self.assertEqual(self.client.get('/api/pedidos/').data, [])

        self.authenticate(self.gestor)
        response = self.client.post(
            f'/api/pedidos/{pedido.id}/atribuir_operador/',
            {'operador_id': self.operador.id, 'updated_at': self.version(pedido)},
            format='json',
        )
        self.assertEqual(response.status_code, 200, response.data)

        self.authenticate(self.operador)
        self.assertEqual(len(self.client.get('/api/pedidos/').data), 1)
        response = self.client.post(
            f'/api/pedidos/{pedido.id}/iniciar_producao/',
            {'updated_at': self.version(pedido)},
            format='json',
        )
        self.assertEqual(response.status_code, 200, response.data)

        entregavel = SimpleUploadedFile('projeto_final.stl', b'solid cadify\nendsolid cadify')
        response = self.client.post(
            f'/api/pedidos/{pedido.id}/finalizar_caso/',
            {'arquivo_entregavel': entregavel, 'updated_at': self.version(pedido)},
            format='multipart',
        )
        self.assertEqual(response.status_code, 200, response.data)

        self.authenticate(self.gestor)
        response = self.client.post(
            f'/api/pedidos/{pedido.id}/aprovar_caso/',
            {'updated_at': self.version(pedido)},
            format='json',
        )
        self.assertEqual(response.status_code, 200, response.data)

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'FINALIZADO')
        self.assertEqual(Historico_Pedidos.objects.filter(pedido=pedido).count(), 5)

    def test_dentista_nao_pode_iniciar_producao(self):
        pedido = self.create_order()
        pedido.operador = self.operador
        pedido.save()

        self.authenticate(self.dentista)
        response = self.client.post(
            f'/api/pedidos/{pedido.id}/iniciar_producao/',
            {'updated_at': self.version(pedido)},
            format='json',
        )

        self.assertEqual(response.status_code, 403)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'PENDENTE')

    def test_atribuicao_com_id_em_formato_invalido_retorna_400(self):
        pedido = self.create_order()
        self.authenticate(self.gestor)

        response = self.client.post(
            f'/api/pedidos/{pedido.id}/atribuir_operador/',
            {'operador_id': [self.operador.id], 'updated_at': self.version(pedido)},
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        pedido.refresh_from_db()
        self.assertIsNone(pedido.operador)

    def test_operador_nao_atribuido_nao_acessa_pedido(self):
        pedido = self.create_order()
        pedido.operador = self.operador
        pedido.save()

        self.authenticate(self.outro_operador)
        response = self.client.get(f'/api/pedidos/{pedido.id}/')

        self.assertEqual(response.status_code, 404)

    def test_aprovacao_fora_de_em_aprovacao_e_rejeitada(self):
        pedido = self.create_order()
        self.authenticate(self.gestor)

        self.authenticate(self.gestor)
        response = self.client.post(
            f'/api/pedidos/{pedido.id}/aprovar_caso/',
            {'updated_at': self.version(pedido)},
            format='json',
        )

        self.assertEqual(response.status_code, 409)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'PENDENTE')

    def test_apenas_dentista_cria_pedido(self):
        self.authenticate(self.operador)
        response = self.client.post('/api/pedidos/', PEDIDO_PAYLOAD, format='json')
        self.assertEqual(response.status_code, 403)

    def test_odontograma_invalido_e_rejeitado(self):
        self.authenticate(self.dentista)
        payload = {**PEDIDO_PAYLOAD, 'elementos': json.dumps({'99': ['Coroa']})}

        response = self.client.post('/api/pedidos/', payload, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('elementos', response.data)

    def test_anexo_com_extensao_nao_permitida_e_rejeitado(self):
        pedido = self.create_order()
        arquivo = SimpleUploadedFile('programa.exe', b'MZ')

        response = self.client.post(
            f'/api/pedidos/{pedido.id}/upload_anexo/',
            {'arquivo': arquivo},
            format='multipart',
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(pedido.anexos.count(), 0)

    def test_concorrencia_rejeita_versao_antiga(self):
        pedido = self.create_order()
        versao_antiga = self.version(pedido)
        pedido.observacoes = 'Alteração concorrente'
        pedido.save()

        response = self.client.patch(
            f'/api/pedidos/{pedido.id}/',
            {**PEDIDO_PAYLOAD, 'updated_at': versao_antiga},
            format='json',
        )

        self.assertEqual(response.status_code, 409)

    def test_delete_de_pedido_e_bloqueado_para_preservar_auditoria(self):
        pedido = self.create_order()
        response = self.client.delete(f'/api/pedidos/{pedido.id}/')
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Pedido.objects.filter(id=pedido.id).exists())

    def test_endpoint_me_retorna_usuario_autenticado(self):
        self.authenticate(self.dentista)
        response = self.client.get('/api/usuarios/me/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['id'], self.dentista.id)

    def test_delete_de_usuario_realiza_inativacao_logica(self):
        self.authenticate(self.gestor)
        response = self.client.delete(f'/api/usuarios/{self.operador.id}/')
        self.assertEqual(response.status_code, 204)
        self.operador.refresh_from_db()
        self.assertFalse(self.operador.is_active)
        self.assertTrue(self.operador.esta_arquivado)

    def test_cro_nao_pode_ser_apagado_do_perfil_do_dentista(self):
        self.authenticate(self.dentista)
        response = self.client.patch(
            f'/api/usuarios/{self.dentista.id}/',
            {'cro': ''},
            format='json',
        )
        self.assertEqual(response.status_code, 400)

    def test_gestor_nao_pode_desativar_a_propria_conta_via_patch(self):
        self.authenticate(self.gestor)
        response = self.client.patch(
            f'/api/usuarios/{self.gestor.id}/', {'is_active': False}, format='json',
        )
        self.assertEqual(response.status_code, 403, response.data)
        self.gestor.refresh_from_db()
        self.assertTrue(self.gestor.is_active)

    def test_cadastro_com_perfil_padrao_de_dentista_exige_cro(self):
        self.authenticate(self.gestor)
        payload = {'username': 'dentista_padrao', 'password': 'SenhaForte123'}
        response = self.client.post('/api/usuarios/', payload, format='json')
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn('cro', response.data)
        self.assertFalse(Usuario.objects.filter(username=payload['username']).exists())

        response = self.client.post('/api/usuarios/', {**payload, 'cro': '123-SP'}, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['role'], 'DENTISTA')

    def test_servico_recusa_valor_negativo_no_cadastro_e_na_edicao(self):
        self.authenticate(self.gestor)
        payload = {'nome': 'Serviço de teste de valor', 'valor': '-0.01'}
        response = self.client.post('/api/servicos/', payload, format='json')
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn('valor', response.data)

        created = self.client.post('/api/servicos/', {**payload, 'valor': '0.00'}, format='json')
        self.assertEqual(created.status_code, 201, created.data)
        response = self.client.patch(
            f"/api/servicos/{created.data['id']}/", {'valor': '-0.01'}, format='json',
        )
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn('valor', response.data)
        self.assertEqual(Servico.objects.get(pk=created.data['id']).valor, Decimal('0.00'))

    def assign_order(self, pedido):
        pedido.operador = self.operador
        pedido.save()

    def action(self, pedido, action, data=None):
        return self.client.post(f'/api/pedidos/{pedido.id}/{action}/',
                                {'updated_at': self.version(pedido), **(data or {})}, format='json')

    def test_correcao_cliente_retorna_a_fila_com_historico(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        self.authenticate(self.operador)
        self.assertEqual(self.action(pedido, 'iniciar_producao').status_code, 200)
        self.assertEqual(self.action(pedido, 'solicitar_retrabalho_cliente', {'motivo_retrabalho': 'Enviar novo escaneamento'}).status_code, 200)
        self.authenticate(self.dentista)
        response = self.client.patch(f'/api/pedidos/{pedido.id}/', {'observacoes': 'Arquivo corrigido', 'updated_at': self.version(pedido)}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'RETRABALHO_CLIENTE')
        self.assertEqual(self.action(pedido, 'satisfazer_solicitacao', {'resposta':'Informações corrigidas e arquivo conferido.'}).status_code,200)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'PENDENTE')
        self.assertEqual(pedido.operador, self.operador)
        self.assertIsNotNone(pedido.prazo_ajustado)
        self.assertTrue(pedido.historico.filter(status_anterior='RETRABALHO_CLIENTE', status_novo='PENDENTE').exists())

    def test_retrabalho_operador_reentrega_e_aprovacao(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        self.authenticate(self.operador)
        self.action(pedido, 'iniciar_producao')
        def entregar():
            return self.client.post(f'/api/pedidos/{pedido.id}/finalizar_caso/', {'updated_at': self.version(pedido), 'arquivo_entregavel': SimpleUploadedFile('entrega.stl', b'solid teste')}, format='multipart')
        self.assertEqual(entregar().status_code, 200)
        self.authenticate(self.gestor)
        self.assertEqual(self.action(pedido, 'solicitar_retrabalho', {'motivo_retrabalho': 'Ajustar contato'}).status_code, 200)
        self.authenticate(self.operador)
        self.assertEqual(self.action(pedido, 'iniciar_producao').status_code, 200)
        self.assertEqual(entregar().status_code, 200)
        self.authenticate(self.gestor)
        self.assertEqual(self.action(pedido, 'aprovar_caso').status_code, 200)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'FINALIZADO')
        self.assertEqual(pedido.historico.count(), 7)

    def test_retrabalho_sem_motivo_e_entrega_sem_arquivo_sao_rejeitados(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        self.authenticate(self.operador)
        self.action(pedido, 'iniciar_producao')
        self.assertEqual(self.action(pedido, 'solicitar_retrabalho_cliente').status_code, 400)
        self.assertEqual(self.action(pedido, 'finalizar_caso').status_code, 400)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'INICIADO')

    def test_cancelado_nao_pode_ser_iniciado_ou_editado(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        response = self.action(pedido, 'cancelar_caso', {'motivo':'Pedido duplicado'})
        self.assertEqual(response.status_code, 200)
        self.authenticate(self.gestor)
        self.assertEqual(self.action(pedido, 'decidir_cancelamento', {'solicitacao':response.data['solicitacao'],'aceitar':True,'justificativa':'Duplicidade confirmada'}).status_code, 200)
        self.authenticate(self.operador)
        self.assertEqual(self.action(pedido, 'iniciar_producao').status_code, 409)
        self.authenticate(self.dentista)
        self.assertEqual(self.client.patch(f'/api/pedidos/{pedido.id}/', {'nome_paciente': 'Alterado'}, format='json').status_code, 403)

    def batch_payload(self, pedidos):
        return {'operador_id': self.operador.id, 'pedidos': [{'id': p.id, 'updated_at': self.version(p)} for p in pedidos]}

    def test_atribuicao_lote_e_atomica_e_auditada(self):
        pedidos = [self.create_order(), self.create_order()]
        payload = self.batch_payload(pedidos)
        self.authenticate(self.gestor)
        response = self.client.post('/api/pedidos/atribuir_lote/', payload, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['quantidade'], 2)
        self.assertEqual(Pedido.objects.filter(operador=self.operador).count(), 2)
        self.assertEqual(Historico_Pedidos.objects.filter(detalhes_alteracao__contains='em lote').count(), 2)

    def test_lote_desatualizado_nao_atribui_nenhum_pedido(self):
        pedidos = [self.create_order(), self.create_order()]
        payload = self.batch_payload(pedidos)
        pedidos[1].save()
        self.authenticate(self.gestor)
        response = self.client.post('/api/pedidos/atribuir_lote/', payload, format='json')
        self.assertEqual(response.status_code, 409)
        self.assertEqual(Pedido.objects.filter(operador=self.operador).count(), 0)
        self.assertEqual(Historico_Pedidos.objects.filter(detalhes_alteracao__contains='em lote').count(), 0)

    def test_lote_com_status_invalido_nao_atribui_nenhum(self):
        pedidos = [self.create_order(), self.create_order()]
        pedidos[1].status = 'FINALIZADO'
        pedidos[1].save()
        payload = self.batch_payload(pedidos)
        self.authenticate(self.gestor)
        self.assertEqual(self.client.post('/api/pedidos/atribuir_lote/', payload, format='json').status_code, 409)
        self.assertFalse(Pedido.objects.filter(operador=self.operador).exists())

    def test_lote_rejeita_operador_inativo_e_payload_invalido(self):
        pedido = self.create_order()
        payload = self.batch_payload([pedido])
        self.authenticate(self.gestor)
        for invalid in [[], [payload['pedidos'][0]] * 2, [{'id': pedido.id, 'updated_at': 'invalida'}], [{'id': pedido.id, 'updated_at': '2026-11-01T10:00:00'}], [{'id': 'abc', 'updated_at': self.version(pedido)}]]:
            with self.subTest(invalid=invalid):
                self.assertEqual(self.client.post('/api/pedidos/atribuir_lote/', {**payload, 'pedidos': invalid}, format='json').status_code, 400)
        self.operador.is_active = False
        self.operador.save()
        self.assertEqual(self.client.post('/api/pedidos/atribuir_lote/', payload, format='json').status_code, 400)

    def test_lote_rejeita_pedido_inexistente_sem_alterar_outros(self):
        pedido = self.create_order()
        payload = self.batch_payload([pedido])
        payload['pedidos'].append({'id': 999999, 'updated_at': self.version(pedido)})
        self.authenticate(self.gestor)
        self.assertEqual(self.client.post('/api/pedidos/atribuir_lote/', payload, format='json').status_code, 404)
        pedido.refresh_from_db()
        self.assertIsNone(pedido.operador)

    def test_apenas_gestor_distribui_lote(self):
        pedido = self.create_order()
        payload = self.batch_payload([pedido])
        for user in [self.dentista, self.operador]:
            self.authenticate(user)
            self.assertEqual(self.client.post('/api/pedidos/atribuir_lote/', payload, format='json').status_code, 403)

    def test_valor_por_elemento_arcada_e_boca_sem_cobrar_dentes_repetidos(self):
        Servico.objects.create(nome='Coroa', tipo='ELEMENTO', valor='100.10')
        Servico.objects.create(nome='Protocolo', tipo='ARCADA', valor='250.00')
        Servico.objects.create(nome='Planejamento', tipo='BOCA', valor='300.00')
        self.authenticate(self.dentista)
        payload = {**PEDIDO_PAYLOAD, 'elementos': json.dumps({'11': ['Coroa', 'Protocolo', 'Planejamento'], '12': ['Coroa', 'Protocolo', 'Planejamento'], '31': ['Protocolo', 'Planejamento']})}
        response = self.client.post('/api/pedidos/', payload, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['valor_total'], '1000.20')
        self.assertEqual({i['servico']: i['quantidade'] for i in response.data['itens_cobranca']}, {'Coroa': 2, 'Protocolo': 2, 'Planejamento': 1})

    def test_valor_preservado_apos_mudar_catalogo_e_corrigir_observacoes(self):
        servico = Servico.objects.create(nome=PEDIDO_PAYLOAD['tipo_servico'], valor='120.50')
        pedido = self.create_order()
        servico.valor = Decimal('999.00')
        servico.save()
        self.assertEqual(self.client.patch(f'/api/pedidos/{pedido.id}/', {'observacoes': 'Nova observação', 'updated_at': self.version(pedido), 'valor_total': '0.01'}, format='json').status_code, 200)
        pedido.refresh_from_db()
        self.assertEqual(pedido.valor_total, Decimal('120.50'))
        response = self.client.patch(f'/api/pedidos/{pedido.id}/', {'elementos': json.dumps({'11': [servico.nome], '12': [servico.nome]}), 'updated_at': self.version(pedido)}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['valor_total'], '241.00')

    def test_financeiro_isola_dentista_e_exclui_nao_finalizados(self):
        Servico.objects.create(nome=PEDIDO_PAYLOAD['tipo_servico'], valor='150.25')
        pedido = self.create_order()
        pedido.status = 'FINALIZADO'
        pedido.data_conclusao = timezone.now()
        pedido.save()
        self.create_order()  # pendente
        Pedido.objects.create(dentista=self.outro_dentista, nome_paciente='Outro cliente', status='FINALIZADO', data_conclusao=timezone.now(), valor_total='900.00')
        Pedido.objects.create(dentista=self.dentista, nome_paciente='Cancelado', status='CANCELADO', data_conclusao=timezone.now(), valor_total='100.00')
        response = self.client.get('/api/pedidos/financeiro/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['quantidade'], 1)
        self.assertEqual(response.data['total'], '150.25')
        self.authenticate(self.gestor)
        self.assertEqual(self.client.get('/api/pedidos/financeiro/').data['quantidade'], 2)
        self.authenticate(self.operador)
        self.assertEqual(self.client.get('/api/pedidos/financeiro/').status_code, 403)

    def test_financeiro_sinaliza_legado_sem_inventar_preco(self):
        pedido = self.create_order()
        pedido.status = 'FINALIZADO'
        pedido.data_conclusao = timezone.now()
        pedido.save()
        response = self.client.get('/api/pedidos/financeiro/')
        self.assertEqual(response.data['sem_valor'], 1)
        self.assertEqual(response.data['total'], '0.00')
        self.assertIsNone(response.data['pedidos'][0]['valor_total'])

    def test_financeiro_filtra_conclusao_no_fuso_local_e_valida_mes(self):
        self.authenticate(self.dentista)
        Pedido.objects.create(dentista=self.dentista, nome_paciente='Virada do mês', status='FINALIZADO', data_conclusao=datetime(2026, 11, 1, 1, tzinfo=ZoneInfo('UTC')), valor_total='55.00')
        self.assertEqual(self.client.get('/api/pedidos/financeiro/?mes=2026-10').data['quantidade'], 1)
        self.assertEqual(self.client.get('/api/pedidos/financeiro/?mes=2026-11').data['quantidade'], 0)
        for mes in ['2026-13', '2026-00', 'abc', '0000-01']:
            self.assertEqual(self.client.get(f'/api/pedidos/financeiro/?mes={mes}').status_code, 400)

    def test_perfil_persiste_dados_senha_e_preserva_permissoes(self):
        self.authenticate(self.dentista)
        response = self.client.patch(f'/api/usuarios/{self.dentista.id}/', {'first_name': 'Nome atualizado', 'telefone': '16999990000', 'password': 'NovaSenha123', 'role': 'ADMIN', 'is_superuser': True}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.dentista.refresh_from_db()
        self.assertEqual(self.dentista.first_name, 'Nome atualizado')
        self.assertTrue(self.dentista.check_password('NovaSenha123'))
        self.assertEqual(self.dentista.role, 'DENTISTA')
        self.assertFalse(self.dentista.is_superuser)
        self.assertEqual(self.client.patch(f'/api/usuarios/{self.outro_dentista.id}/', {'first_name': 'Invasão'}, format='json').status_code, 404)

    def test_calendario_leitura_publico_autenticado_edicao_so_gestor(self):
        self.authenticate(self.dentista)
        self.assertEqual(self.client.get('/api/dia-excecao/').status_code, 200)
        payload = {'data': '2026-12-25', 'trabalha': False, 'descricao': 'Feriado'}
        self.assertEqual(self.client.post('/api/dia-excecao/', payload, format='json').status_code, 403)
        self.authenticate(self.gestor)
        response = self.client.post('/api/dia-excecao/', payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(DiaExcecao.objects.filter(data='2026-12-25').exists())

    def test_versao_malformada_e_rejeitada_sem_erro_interno(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        self.authenticate(self.operador)
        for versao in ['invalida', '2026-11-08T10:00:00', {'valor': 1}]:
            self.assertEqual(self.client.post(f'/api/pedidos/{pedido.id}/iniciar_producao/', {'updated_at': versao}, format='json').status_code, 409)

    def test_servicos_malformados_retornam_400(self):
        self.authenticate(self.dentista)
        for value in [[{}], [1], [''], []]:
            response = self.client.post('/api/pedidos/', {**PEDIDO_PAYLOAD, 'elementos': json.dumps({'11': value})}, format='json')
            self.assertEqual(response.status_code, 400, response.data)

    def test_edicao_de_legado_sem_json_nao_falha_no_financeiro(self):
        pedido = self.create_order()
        pedido.elementos = 'legado'
        pedido.save()
        response = self.client.patch(f'/api/pedidos/{pedido.id}/', {'observacoes': 'Conferir cadastro antigo', 'updated_at': self.version(pedido)}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        pedido.refresh_from_db()
        self.assertIsNone(pedido.valor_total)

    def test_atender_solicitacao_registra_informacao_sem_editar_pedido(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        pedido.valor_total = Decimal('175.00')
        pedido.save()
        self.authenticate(self.operador)
        self.assertEqual(self.action(pedido, 'solicitar_retrabalho_cliente', {'motivo_retrabalho': 'Qual a marca do componente?'}).status_code, 200)
        self.authenticate(self.dentista)
        detail = self.client.get(f'/api/pedidos/{pedido.id}/')
        self.assertEqual(detail.data['pendencia_cliente'], 'Qual a marca do componente?')
        payload = {'resposta': 'Componente modelo Alpha 4.1.', 'updated_at': self.version(pedido)}
        response = self.client.post(f'/api/pedidos/{pedido.id}/satisfazer_solicitacao/', payload, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'PENDENTE')
        self.assertEqual(pedido.operador, self.operador)
        self.assertEqual(pedido.valor_total, Decimal('175.00'))
        self.assertEqual(pedido.observacoes, PEDIDO_PAYLOAD['observacoes'])
        self.assertEqual(json.loads(pedido.elementos), json.loads(PEDIDO_PAYLOAD['elementos']))
        self.assertIsNotNone(pedido.prazo_ajustado)
        self.assertIn('Componente modelo Alpha 4.1.', pedido.historico.first().detalhes_alteracao)
        self.assertIsNone(response.data['pendencia_cliente'])
        count = pedido.historico.count()
        self.assertEqual(self.client.post(f'/api/pedidos/{pedido.id}/satisfazer_solicitacao/', payload, format='json').status_code, 409)
        self.assertEqual(pedido.historico.count(), count)

    def test_atender_solicitacao_valida_autor_estado_texto_e_versao(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        self.authenticate(self.operador)
        self.action(pedido, 'solicitar_retrabalho_cliente', {'motivo_retrabalho': 'Confirmar referencia'})
        payload = {'resposta': 'Referencia confirmada', 'updated_at': self.version(pedido)}
        self.assertEqual(self.client.post(f'/api/pedidos/{pedido.id}/satisfazer_solicitacao/', payload, format='json').status_code, 403)
        self.authenticate(self.outro_dentista)
        self.assertEqual(self.client.post(f'/api/pedidos/{pedido.id}/satisfazer_solicitacao/', payload, format='json').status_code, 404)
        self.authenticate(self.dentista)
        for value in ['', '  ', None, 2, 'x' * 4001]:
            self.assertEqual(self.client.post(f'/api/pedidos/{pedido.id}/satisfazer_solicitacao/', {**payload, 'resposta': value}, format='json').status_code, 400)
        self.assertEqual(self.client.post(f'/api/pedidos/{pedido.id}/satisfazer_solicitacao/', {'resposta': 'Resposta'}, format='json').status_code, 400)
        pedido.save()
        self.assertEqual(self.client.post(f'/api/pedidos/{pedido.id}/satisfazer_solicitacao/', payload, format='json').status_code, 409)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'RETRABALHO_CLIENTE')

    def test_resposta_nao_aceita_pedido_sem_solicitacao_pendente(self):
        pedido = self.create_order()
        self.assertEqual(self.action(pedido, 'satisfazer_solicitacao', {'resposta': 'Info'}).status_code, 409)

    def test_os_cliente_opcional_persiste_e_nao_exige_unicidade_global(self):
        self.authenticate(self.dentista)
        response = self.client.post('/api/pedidos/', {**PEDIDO_PAYLOAD, 'os_cliente': 'CLI-2026-42'}, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['os_cliente'], 'CLI-2026-42')
        self.authenticate(self.outro_dentista)
        self.assertEqual(self.client.post('/api/pedidos/', {**PEDIDO_PAYLOAD, 'os_cliente': 'CLI-2026-42'}, format='json').status_code, 201)

    def make_search_order(self, **fields):
        return Pedido.objects.create(**{'dentista': self.dentista, 'nome_paciente': 'Paciente Busca', 'tipo_servico': 'Coroa', 'dentes': '11', **fields})

    def test_acompanhamento_oculta_finalizado_no_limite_exato_de_sete_dias(self):
        now = timezone.now()
        old = self.make_search_order(status='FINALIZADO', data_conclusao=now-timedelta(days=7))
        recent = self.make_search_order(status='FINALIZADO', data_conclusao=now-timedelta(days=7)+timedelta(microseconds=1))
        active = self.make_search_order(status='INICIADO')
        canceled = self.make_search_order(status='CANCELADO')
        self.authenticate(self.dentista)
        with patch('pedidos.order_queries.timezone.now', return_value=now):
            response = self.client.get('/api/pedidos/consulta/')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual({p['id'] for p in response.data['results']}, {recent.id, active.id})
        historical = self.client.get('/api/pedidos/consulta/?escopo=todos')
        self.assertEqual({p['id'] for p in historical.data['results']}, {old.id, recent.id, active.id, canceled.id})
        self.assertTrue(Pedido.objects.filter(pk=old.id).exists())

    def test_consulta_combina_filtros_e_preserva_isolamento_do_cliente(self):
        target = self.make_search_order(nome_paciente='Ana Silva', os_cliente='REF-42', status='RETRABALHO_CLIENTE', urgente=True)
        self.make_search_order(nome_paciente='Ana Silva', os_cliente='REF-42', status='INICIADO')
        self.make_search_order(dentista=self.outro_dentista, nome_paciente='Ana Silva', os_cliente='REF-42', status='RETRABALHO_CLIENTE', urgente=True)
        self.authenticate(self.dentista)
        response = self.client.get('/api/pedidos/consulta/', {'escopo': 'todos', 'paciente': 'ana', 'os_cliente': 'ref-42', 'urgente': 'true', 'retrabalho': 'true', 'aguardando_cliente': 'true', 'dentista': self.dentista.id})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual([p['id'] for p in response.data['results']], [target.id])
        self.assertEqual(len(response.data['dentistas']), 1)
        self.assertEqual(self.client.get('/api/pedidos/consulta/', {'dentista': self.outro_dentista.id}).data['count'], 0)
        self.assertEqual(self.client.get('/api/pedidos/consulta/', {'busca': 'REF-42'}).data['count'], 2)
        self.assertEqual(self.client.get('/api/pedidos/consulta/', {'os': target.id}).data['count'], 1)

    def test_intervalos_incluem_dia_final_inteiro_no_fuso_local(self):
        order = self.make_search_order(prazo_original=datetime(2026, 11, 1, 15, tzinfo=ZoneInfo('America/Sao_Paulo')), prazo_ajustado=datetime(2026, 11, 3, 15, tzinfo=ZoneInfo('America/Sao_Paulo')))
        Pedido.objects.filter(pk=order.pk).update(data_criacao=datetime(2026, 11, 1, 23, 59, 59, 999999, tzinfo=ZoneInfo('America/Sao_Paulo')))
        other = self.make_search_order()
        Pedido.objects.filter(pk=other.pk).update(data_criacao=datetime(2026, 11, 2, 0, tzinfo=ZoneInfo('America/Sao_Paulo')))
        self.authenticate(self.dentista)
        response = self.client.get('/api/pedidos/consulta/', {'solicitado_de': '2026-11-01', 'solicitado_ate': '2026-11-01'})
        self.assertEqual([p['id'] for p in response.data['results']], [order.id])
        self.assertEqual(self.client.get('/api/pedidos/consulta/', {'entrega_de': '2026-11-03', 'entrega_ate': '2026-11-03'}).data['count'], 1)
        self.assertEqual(self.client.get('/api/pedidos/consulta/', {'entrega_de': '2026-11-01', 'entrega_ate': '2026-11-01'}).data['count'], 0)

    def test_paginacao_e_ordenacao_no_servidor_sem_quebrar_lista_existente(self):
        Pedido.objects.bulk_create([Pedido(dentista=self.dentista, nome_paciente=f'Caso {i}', tipo_servico='Coroa', dentes='11') for i in range(45)])
        self.authenticate(self.dentista)
        first = self.client.get('/api/pedidos/consulta/', {'ordenacao': 'os_asc'}).data
        second = self.client.get('/api/pedidos/consulta/', {'ordenacao': 'os_asc', 'pagina': 2}).data
        third = self.client.get('/api/pedidos/consulta/', {'ordenacao': 'os_asc', 'pagina': 3}).data
        self.assertEqual(first['count'], 45)
        self.assertEqual([len(p['results']) for p in [first, second, third]], [20, 20, 5])
        ids = [p['id'] for result in [first, second, third] for p in result['results']]
        self.assertEqual(ids, sorted(set(ids)))
        self.assertIsInstance(self.client.get('/api/pedidos/').data, list)

    def test_consulta_rejeita_parametros_invalidos_e_intervalos_invertidos(self):
        self.authenticate(self.dentista)
        invalids = [{'os': '-1'}, {'pagina': '0'}, {'urgente': 'talvez'}, {'situacao': 'INVALIDO'}, {'escopo': 'invalido'}, {'ordenacao': 'senha'}, {'solicitado_de': '2026-11-04', 'solicitado_ate': '2026-11-01'}, {'concluido_de': 'invalido'}, {'entrega_de': '2026-11-04', 'entrega_ate': '2026-11-01'}]
        for params in invalids:
            with self.subTest(params=params):
                self.assertEqual(self.client.get('/api/pedidos/consulta/', params).status_code, 400)
        self.assertEqual(self.client.get('/api/pedidos/consulta/?pagina=999').status_code, 404)

    def test_consulta_operador_so_ve_atribuidos_e_gestor_ve_todos(self):
        self.make_search_order(operador=self.operador)
        self.make_search_order(dentista=self.outro_dentista)
        self.authenticate(self.operador)
        self.assertEqual(self.client.get('/api/pedidos/consulta/').data['count'], 1)
        self.authenticate(self.gestor)
        self.assertEqual(self.client.get('/api/pedidos/consulta/').data['count'], 2)

    def test_filtro_conclusao_e_booleanos_negativos(self):
        finished = self.make_search_order(status='FINALIZADO', data_conclusao=datetime(2026, 11, 1, 23, 59, tzinfo=ZoneInfo('America/Sao_Paulo')))
        self.make_search_order(status='FINALIZADO', urgente=True, data_conclusao=datetime(2026, 11, 2, 0, tzinfo=ZoneInfo('America/Sao_Paulo')))
        self.make_search_order(status='RETRABALHO_CLIENTE', urgente=True)
        self.authenticate(self.dentista)
        response = self.client.get('/api/pedidos/consulta/', {'escopo': 'todos', 'concluido_de': '2026-11-01', 'concluido_ate': '2026-11-01', 'situacao': 'FINALIZADO', 'urgente': 'false', 'retrabalho': 'false', 'aguardando_cliente': 'false'})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual([p['id'] for p in response.data['results']], [finished.id])

    def test_motivo_cliente_nao_e_substituido_por_evento_de_urgencia(self):
        pedido = self.create_order()
        self.assign_order(pedido)
        self.authenticate(self.operador)
        self.action(pedido, 'solicitar_retrabalho_cliente', {'motivo_retrabalho': 'Confirmar modelo Alpha'})
        self.authenticate(self.dentista)
        pedido.refresh_from_db()
        pedido.valor_base = Decimal('100.00')
        pedido.save()
        self.assertEqual(self.action(pedido, 'alternar_urgencia').status_code, 200)
        self.assertEqual(self.client.get(f'/api/pedidos/{pedido.id}/').data['pendencia_cliente'], 'Confirmar modelo Alpha')


class EvolucaoR2Test(APITestCase):
    def setUp(self):
        self.dentista=Usuario.objects.create_user(username='cliente_r2',role='DENTISTA',cro='42')
        self.gestor=Usuario.objects.create_user(username='gestor_r2',role='GESTOR')
        self.outro=Usuario.objects.create_user(username='outro_r2',role='DENTISTA',cro='43')
        for nome,tipo in [('Elemento','ELEMENTO'),('Arcada','ARCADA'),('Boca','BOCA')]: Servico.objects.create(nome=nome,tipo=tipo,valor=100)
        self.client.force_authenticate(self.dentista)

    def criar(self, itens=None, **extras):
        extras.setdefault('idade_paciente',42)
        return self.client.post('/api/pedidos/',dict(nome_paciente='Paciente',tipo_servico='Teste',dentes='',itens_solicitados=itens or [{'servico':'Boca','alvos':[]}],**extras),format='json')

    def test_boca_sem_dentes_e_preco_urgente(self):
        r=self.criar(urgente=True,idade_paciente=42)
        self.assertEqual(r.status_code,201,r.data)
        p=Pedido.objects.get(pk=r.data['id'])
        self.assertEqual(p.dentes,'');self.assertEqual(json.loads(p.elementos),{})
        self.assertEqual(p.valor_total,100);self.assertEqual(p.valor_base,100)
        self.assertEqual(p.itens.get().abrangencia,'BOCA')
        for esperado in [100,100,100]:
            r=self.client.post(f'/api/pedidos/{p.id}/alternar_urgencia/',{'updated_at':p.updated_at.isoformat()},format='json')
            self.assertEqual(r.status_code,200,r.data);p.refresh_from_db();self.assertEqual(p.valor_total,esperado)

    def test_arcadas_e_elementos_sem_duplicar(self):
        r=self.criar([{'servico':'Arcada','alvos':['SUPERIOR','INFERIOR','SUPERIOR']},{'servico':'Elemento','alvos':['11','12']}])
        self.assertEqual(r.status_code,201,r.data);p=Pedido.objects.get(pk=r.data['id'])
        self.assertEqual(p.valor_total,400);self.assertEqual(p.dentes,'11, 12');self.assertEqual(p.itens.count(),2)

    def test_idade_e_alvos_invalidos(self):
        self.assertEqual(self.criar(idade_paciente=-1).status_code,400)
        self.assertEqual(self.criar([{'servico':'Arcada','alvos':['11']}]).status_code,400)
        self.assertEqual(self.criar([{'servico':'Elemento','alvos':[]}]).status_code,400)

    def test_complementares_familia_e_isolamento(self):
        raiz=self.criar().data['id']
        self.assertEqual(self.criar(origem=raiz).status_code,400)
        legado=Pedido.objects.create(dentista=self.dentista,nome_paciente='Legado',tipo_servico='Boca',dentes='',origem_id=raiz,raiz_id=raiz,sequencia=1)
        self.assertEqual(len(self.client.get(f'/api/pedidos/{legado.id}/familia/').data),2)
        self.client.force_authenticate(self.outro)
        self.assertEqual(self.criar(origem=raiz).status_code,400)
        self.assertEqual(self.client.get(f'/api/pedidos/{raiz}/familia/').status_code,404)

    def test_gestor_libera_cliente_solicita_retrabalho(self):
        r=self.criar();p=Pedido.objects.get(pk=r.data['id']);p.status='EM_APROVACAO';p.arquivo_entregavel='entregas/teste.stl';p.save()
        self.assertIsNone(self.client.get(f'/api/pedidos/{p.id}/').data['arquivo_entregavel'])
        self.assertEqual(self.client.post(f'/api/pedidos/{p.id}/aprovar_caso/',{'updated_at':p.updated_at.isoformat()},format='json').status_code,403)
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.client.post(f'/api/pedidos/{p.id}/aprovar_caso/',{'updated_at':p.updated_at.isoformat()},format='json').status_code,200)
        self.client.force_authenticate(self.dentista);p.refresh_from_db()
        self.assertTrue(self.client.get(f'/api/pedidos/{p.id}/').data['arquivo_entregavel'])
        self.assertEqual(self.client.post(f'/api/pedidos/{p.id}/solicitar_retrabalho/',{'updated_at':p.updated_at.isoformat(),'motivo_retrabalho':'Ajustar contato'},format='json').status_code,200)

    def test_orcamento_calcula_no_servidor(self):
        r=self.client.post('/api/pedidos/orcamento/',{'nome_paciente':'Teste','idade_paciente':42,'tipo_servico':'Boca','dentes':'','itens_solicitados':[{'servico':'Boca','alvos':[]}]},format='json')
        self.assertEqual(r.status_code,200,r.data);self.assertNotIn('prazo_urgente',r.data);self.assertNotIn('urgente',r.data)

    def test_preco_confirmado_obsoleto_recusado_sem_criar(self):
        self.assertEqual(self.criar(valor_confirmado='99.00').status_code,400)
        self.assertEqual(Pedido.objects.count(),0)

    def test_edicao_sem_dentes_preserva_base_e_nao_acumula_fator(self):
        r=self.criar(urgente=True);p=Pedido.objects.get(pk=r.data['id'])
        Servico.objects.filter(nome='Boca').update(valor=999)
        r=self.client.patch(f'/api/pedidos/{p.id}/',{'updated_at':p.updated_at.isoformat(),'itens_solicitados':[{'servico':'Boca','alvos':[]}],'urgente':True},format='json')
        self.assertEqual(r.status_code,200,r.data);p.refresh_from_db()
        self.assertEqual(p.valor_total,100);self.assertEqual(p.itens.count(),1)

    def test_busca_codigo_complementar(self):
        raiz=self.criar().data['id'];legado=Pedido.objects.create(dentista=self.dentista,nome_paciente='Legado',tipo_servico='Boca',dentes='',origem_id=raiz,raiz_id=raiz,sequencia=1)
        a=self.client.get(f'/api/pedidos/{legado.id}/')
        for field in ['os','busca']:
            r=self.client.get('/api/pedidos/consulta/',{field:a.data['codigo'],'escopo':'todos'})
            self.assertEqual(r.status_code,200,r.data);self.assertEqual([i['id'] for i in r.data['results']],[a.data['id']])
        p=Pedido.objects.get(pk=a.data['id']);self.assertFalse(p.anexos.exists());self.assertIsNone(p.operador);self.assertFalse(p.urgente)

    def test_download_bloqueado_antes_de_liberacao_e_cliente_alheio(self):
        r=self.criar();p=Pedido.objects.get(pk=r.data['id']);p.status='EM_APROVACAO';p.save()
        self.assertEqual(self.client.get(f'/api/pedidos/{p.id}/baixar_entrega/').status_code,403)
        self.client.force_authenticate(self.outro)
        self.assertEqual(self.client.get(f'/api/pedidos/{p.id}/baixar_entrega/').status_code,404)


class InteracoesR2Test(APITestCase):
    def setUp(self):
        self.cliente=Usuario.objects.create_user(username='cliente_notif',role='DENTISTA',cro='44')
        self.outro=Usuario.objects.create_user(username='outro_notif',role='DENTISTA',cro='45')
        self.gestor=Usuario.objects.create_user(username='gestor_notif',role='GESTOR')
        self.operador=Usuario.objects.create_user(username='operador_notif',role='OPERADOR')
        self.pedido=Pedido.objects.create(dentista=self.cliente,operador=self.operador,nome_paciente='Teste',dentes='11',tipo_servico='Coroa',valor_total=100)
        self.client.force_authenticate(self.cliente)

    def agir(self,action,**data):
        self.pedido.refresh_from_db()
        return self.client.post(f'/api/pedidos/{self.pedido.id}/{action}/',dict(updated_at=self.pedido.updated_at.isoformat(),**data),format='json')

    def test_cancelamento_exige_decisao_sem_cobranca_automatica(self):
        r=self.agir('cancelar_caso',motivo='Duplicado');self.assertEqual(r.status_code,200,r.data)
        self.pedido.refresh_from_db();self.assertEqual(self.pedido.status,'PENDENTE');self.assertEqual(self.pedido.valor_total,100)
        self.assertEqual(self.agir('cancelar_caso',motivo='Repetido').status_code,409)
        self.assertEqual(self.agir('decidir_cancelamento',solicitacao=r.data['solicitacao'],aceitar=True,justificativa='Teste').status_code,403)
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.agir('decidir_cancelamento',solicitacao=r.data['solicitacao'],aceitar=True,justificativa='Confirmado').status_code,200)
        self.assertEqual(self.agir('decidir_cancelamento',solicitacao=r.data['solicitacao'],aceitar=True,justificativa='Repetido').status_code,409)
        self.pedido.refresh_from_db();self.assertEqual(self.pedido.status,'CANCELADO');self.assertEqual(self.pedido.valor_total,100)

    def test_recusa_preserva_estado_e_nova_solicitacao(self):
        r=self.agir('cancelar_caso',motivo='Solicito cancelar')
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.agir('decidir_cancelamento',solicitacao=r.data['solicitacao'],aceitar=False,justificativa='Aguardar esclarecimento').status_code,200)
        self.pedido.refresh_from_db();self.assertEqual(self.pedido.status,'PENDENTE')
        self.client.force_authenticate(self.cliente);self.assertEqual(self.agir('cancelar_caso',motivo='Nova justificativa').status_code,200)

    def test_cancelamento_invalido_concorrente_e_isolado(self):
        self.assertEqual(self.agir('cancelar_caso',motivo=' ').status_code,400)
        r=self.agir('cancelar_caso',motivo='Teste')
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.client.post(f'/api/pedidos/{self.pedido.id}/decidir_cancelamento/',{'solicitacao':r.data['solicitacao'],'aceitar':True,'justificativa':'Teste','updated_at':'2020-01-01T00:00:00Z'},format='json').status_code,409)
        self.client.force_authenticate(self.outro)
        self.assertEqual(self.agir('cancelar_caso',motivo='Teste').status_code,404)

    def test_auditoria_interna_e_motivo_cliente_preservado(self):
        self.client.force_authenticate(self.operador);self.agir('solicitar_retrabalho_cliente',motivo_retrabalho='Confirmar modelo')
        self.client.force_authenticate(self.cliente)
        self.assertEqual(self.client.get(f'/api/pedidos/{self.pedido.id}/historico/').status_code,403)
        self.assertEqual(self.client.get(f'/api/pedidos/{self.pedido.id}/').data['pendencia_cliente'],'Confirmar modelo')
        self.client.force_authenticate(self.gestor);self.assertEqual(self.client.get(f'/api/pedidos/{self.pedido.id}/historico/').status_code,200)

    def test_notificacoes_persistentes_leitura_idempotente_e_isolamento(self):
        self.client.force_authenticate(self.operador);self.agir('iniciar_producao')
        self.client.force_authenticate(self.cliente)
        r=self.client.get('/api/pedidos/notificacoes/');self.assertEqual(r.data['nao_lidas'],1)
        notice=r.data['resultados'][0]['id']
        for _ in range(2):self.assertEqual(self.client.post('/api/pedidos/notificacoes/',{'id':notice},format='json').data['nao_lidas'],0)
        self.client.force_authenticate(self.outro)
        self.assertEqual(self.client.get('/api/pedidos/notificacoes/').data['resultados'],[])
        self.assertEqual(self.client.post('/api/pedidos/notificacoes/',{'id':notice},format='json').status_code,404)
        self.client.force_authenticate(self.cliente);self.assertEqual(self.client.get('/api/pedidos/notificacoes/').data['nao_lidas'],0)

    def test_preferencias_filtro_urgencia_e_evento_desativado(self):
        self.client.patch('/api/pedidos/preferencias_notificacoes/',{'somente_urgentes':True,'inicio':False},format='json')
        self.client.force_authenticate(self.operador);self.agir('iniciar_producao');self.agir('solicitar_retrabalho_cliente',motivo_retrabalho='Confirmar')
        self.client.force_authenticate(self.cliente);self.assertEqual(self.client.get('/api/pedidos/notificacoes/').data['nao_lidas'],0)
        self.pedido.refresh_from_db();self.pedido.status='INICIADO';self.pedido.urgente=True;self.pedido.save()
        self.client.force_authenticate(self.operador);self.agir('solicitar_retrabalho_cliente',motivo_retrabalho='Confirmar urgente')
        self.client.force_authenticate(self.cliente);self.assertEqual(self.client.get('/api/pedidos/notificacoes/').data['nao_lidas'],1)
        self.assertTrue(self.client.get('/api/pedidos/preferencias_notificacoes/').data['somente_urgentes'])

    def test_evento_revertido_nao_notifica_e_deduplicacao(self):
        from django.db import transaction
        from .api_views import registrar_historico
        from .models import Notificacao
        from .notifications import notificar
        try:
            with transaction.atomic():
                registrar_historico(self.pedido,self.operador,'PENDENTE','INICIADO')
                raise ValueError()
        except ValueError:pass
        self.assertFalse(Notificacao.objects.exists())
        evento=registrar_historico(self.pedido,self.operador,'PENDENTE','INICIADO');notificar(evento)
        self.assertEqual(Notificacao.objects.filter(usuario=self.cliente).count(),1)

    def test_gestor_decide_cancelamento_antes_de_liberar(self):
        self.agir('cancelar_caso',motivo='Teste')
        self.pedido.refresh_from_db();self.pedido.status='EM_APROVACAO';self.pedido.save()
        self.client.force_authenticate(self.gestor);self.assertEqual(self.agir('aprovar_caso').status_code,409)


from rest_framework.test import APITransactionTestCase, APIClient

class ComplementarConcorrenciaTest(APITransactionTestCase):
    def test_criacoes_complementares_simultaneas_estao_bloqueadas(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from django.db import close_old_connections
        import time as clock
        cliente=Usuario.objects.create_user(username='concorrencia',role='DENTISTA',cro='46')
        Servico.objects.create(nome='Global concorrente',tipo='BOCA',valor=100)
        raiz=Pedido.objects.create(dentista=cliente,nome_paciente='Origem',tipo_servico='Global',dentes='')
        barrier=Barrier(2)
        def criar(_):
            close_old_connections()
            client=APIClient();client.force_authenticate(cliente)
            barrier.wait()
            for tentativa in range(20):
                response=client.post('/api/pedidos/',{'nome_paciente':'Complementar','idade_paciente':42,'tipo_servico':'Global','itens_solicitados':[{'servico':'Global concorrente','alvos':[]}],'origem':raiz.id},format='json')
                if response.status_code!=409:
                    close_old_connections();return response.status_code,response.data
                clock.sleep(.01)
            close_old_connections();return response.status_code,response.data
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(criar,range(2)))
        self.assertEqual([status for status,_ in results],[400,400],results)
        self.assertFalse(Pedido.objects.filter(raiz=raiz).exists())
