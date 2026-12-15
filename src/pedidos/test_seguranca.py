"""Versão obrigatória nas alterações e política de senhas da API."""
from rest_framework.test import APITestCase

from .models import Pedido, Usuario
from .tests import PEDIDO_PAYLOAD


class VersaoObrigatoriaTest(APITestCase):
    def setUp(self):
        self.dentista = Usuario.objects.create_user(username='dentista', password='SenhaForte123', role='DENTISTA', cro='1-SP')
        self.operador = Usuario.objects.create_user(username='operador', password='SenhaForte123', role='OPERADOR')
        self.gestor = Usuario.objects.create_user(username='gestor', password='SenhaForte123', role='GESTOR')
        self.client.force_authenticate(self.dentista)
        response = self.client.post('/api/pedidos/', PEDIDO_PAYLOAD, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.pedido = Pedido.objects.get(pk=response.data['id'])

    def version(self):
        self.pedido.refresh_from_db()
        return self.pedido.updated_at.isoformat().replace('+00:00', 'Z')

    def test_transicao_sem_versao_e_recusada(self):
        self.client.force_authenticate(self.gestor)
        response = self.client.post(f'/api/pedidos/{self.pedido.id}/atribuir_operador/', {'operador_id': self.operador.id}, format='json')
        self.assertEqual(response.status_code, 409)
        self.pedido.refresh_from_db()
        self.assertIsNone(self.pedido.operador)

    def test_transicao_com_versao_vazia_ou_invalida_e_recusada(self):
        self.client.force_authenticate(self.gestor)
        for versao in ('', 'ontem', '2026-12-14T10:00:00'):  # vazia, inválida e sem fuso
            response = self.client.post(f'/api/pedidos/{self.pedido.id}/atribuir_operador/',
                                        {'operador_id': self.operador.id, 'updated_at': versao}, format='json')
            self.assertEqual(response.status_code, 409, versao)

    def test_transicao_com_versao_atual_e_aceita(self):
        self.client.force_authenticate(self.gestor)
        response = self.client.post(f'/api/pedidos/{self.pedido.id}/atribuir_operador/',
                                    {'operador_id': self.operador.id, 'updated_at': self.version()}, format='json')
        self.assertEqual(response.status_code, 200, response.data)

    def test_edicao_sem_versao_e_recusada(self):
        response = self.client.patch(f'/api/pedidos/{self.pedido.id}/', {'nome_paciente': 'Alterado'}, format='json')
        self.assertEqual(response.status_code, 409)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.nome_paciente, PEDIDO_PAYLOAD['nome_paciente'])


class PoliticaSenhaTest(APITestCase):
    def setUp(self):
        self.gestor = Usuario.objects.create_user(username='gestor', password='SenhaForte123', role='GESTOR')
        self.client.force_authenticate(self.gestor)

    def criar(self, username, senha):
        return self.client.post('/api/usuarios/', {'username': username, 'password': senha, 'role': 'OPERADOR', 'first_name': 'Operador'}, format='json')

    def test_senhas_fracas_sao_recusadas_na_criacao(self):
        for username, senha in [('op1', 'abc12'), ('op2', '12345678'), ('op3', 'password'), ('marcelinho', 'marcelinho1')]:
            response = self.criar(username, senha)
            self.assertEqual(response.status_code, 400, senha)
            self.assertIn('password', response.data)
            self.assertFalse(Usuario.objects.filter(username=username).exists())

    def test_senha_forte_e_aceita(self):
        response = self.criar('op_valido', 'Producao#2026')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(Usuario.objects.get(username='op_valido').check_password('Producao#2026'))

    def test_troca_para_senha_fraca_mantem_a_anterior(self):
        response = self.client.patch(f'/api/usuarios/{self.gestor.id}/', {'password': '123'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.gestor.refresh_from_db()
        self.assertTrue(self.gestor.check_password('SenhaForte123'))

    def test_edicao_sem_senha_nao_exige_validacao(self):
        response = self.client.patch(f'/api/usuarios/{self.gestor.id}/', {'first_name': 'Helena'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
