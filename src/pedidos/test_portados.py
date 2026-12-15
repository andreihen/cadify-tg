"""Funções portadas do main remoto (7e11492): download em ZIP e confirmação de cadastro."""
import io
import re
import zipfile

from django.core.files.base import ContentFile
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Anexo, Pedido, Usuario

MEMORIA = {'default': {'BACKEND': 'django.core.files.storage.memory.InMemoryStorage'},
           'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}}


@override_settings(STORAGES=MEMORIA)
class DownloadZipTest(APITestCase):
    def setUp(self):
        self.cliente = Usuario.objects.create_user(username='cliente_zip', role='DENTISTA', cro='200')
        self.outro = Usuario.objects.create_user(username='outro_zip', role='DENTISTA', cro='201')
        self.operador = Usuario.objects.create_user(username='operador_zip', role='OPERADOR')
        self.p = Pedido.objects.create(dentista=self.cliente, operador=self.operador, nome_paciente='Paciente ZIP',
                                       nome_doutor='Doutor', dentes='11', tipo_servico='Coroa')
        self.anexo('escaneamento.stl', 'CLIENTE')
        self.anexo('rascunho.stl', 'EQUIPE')
        self.anexo('coroa_final.stl', 'EQUIPE', entrega=True)
        self.anexo('retirado.stl', 'CLIENTE', retirado=True)

    def anexo(self, nome, origem, entrega=False, retirado=False):
        a = Anexo(pedido=self.p, origem=origem, entrega=entrega, retirado_em=timezone.now() if retirado else None)
        a.arquivo.save(nome, ContentFile(f'conteudo {nome}'.encode()), save=True)

    def baixar(self, usuario):
        self.client.force_authenticate(usuario)
        return self.client.get(f'/api/pedidos/{self.p.pk}/download_zip/')

    def nomes(self, response):
        conteudo = b''.join(response.streaming_content)
        # O armazenamento pode acrescentar um sufixo ao nome; compara pasta e nome-base.
        return sorted(pasta + '/' + re.split(r'[_.]', nome)[0]
                      for pasta, nome in (n.split('/', 1) for n in zipfile.ZipFile(io.BytesIO(conteudo)).namelist()))

    def test_equipe_recebe_todos_os_arquivos_ativos_separados_por_pasta(self):
        response = self.baixar(self.operador)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/zip')
        self.assertIn(f'OS_{self.p.pk}_arquivos.zip', response['Content-Disposition'])
        self.assertNotIn('Paciente', response['Content-Disposition'])
        self.assertEqual(self.nomes(response), ['cliente/escaneamento', 'entregas/coroa', 'equipe/rascunho'])

    def test_cliente_so_recebe_entrega_depois_de_finalizado(self):
        self.assertEqual(self.nomes(self.baixar(self.cliente)), ['cliente/escaneamento'])
        Pedido.objects.filter(pk=self.p.pk).update(status='FINALIZADO')
        self.assertEqual(self.nomes(self.baixar(self.cliente)), ['cliente/escaneamento', 'entregas/coroa'])

    def test_outro_cliente_nao_acessa(self):
        self.assertEqual(self.baixar(self.outro).status_code, 404)

    def test_sem_arquivos_visiveis_retorna_404(self):
        Anexo.objects.filter(pedido=self.p, origem='CLIENTE').update(retirado_em=timezone.now())
        self.assertEqual(self.baixar(self.cliente).status_code, 404)


class ConfirmacaoCadastroTest(APITestCase):
    def setUp(self):
        self.gestor = Usuario.objects.create_user(username='gestor_cro', role='GESTOR')
        self.dentista = Usuario.objects.create_user(username='dentista_cro', role='DENTISTA', cro='300', cadastro_confirmado=True)
        self.admin = Usuario.objects.create_user(username='admin_cro', role='ADMIN', is_superuser=True)

    def alternar(self, alvo):
        return self.client.post(f'/api/usuarios/{alvo.pk}/alternar_confirmacao/')

    def test_gestor_alterna_confirmacao(self):
        self.client.force_authenticate(self.gestor)
        response = self.alternar(self.dentista)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['cadastro_confirmado'])
        self.assertTrue(self.alternar(self.dentista).data['cadastro_confirmado'])

    def test_dentista_nao_pode_confirmar_o_proprio_cadastro(self):
        self.client.force_authenticate(self.dentista)
        self.assertEqual(self.alternar(self.dentista).status_code, 403)
        self.dentista.refresh_from_db()
        self.assertTrue(self.dentista.cadastro_confirmado)

    def test_gestor_nao_altera_administrador_geral(self):
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.alternar(self.admin).status_code, 403)
