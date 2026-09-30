import json
from datetime import datetime, time
from zoneinfo import ZoneInfo

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APITestCase

from .api_views import calcular_prazo_horas_uteis
from .models import Historico_Pedidos, Pedido, Usuario


PEDIDO_PAYLOAD = {
    'nome_paciente': 'Paciente de Teste',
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

        self.authenticate(self.dentista)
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
        self.authenticate(self.dentista)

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
