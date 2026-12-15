import json
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo
from unittest.mock import patch
from rest_framework.test import APITestCase
from . import test_r3 as fixtures
from .models import Pedido, Servico


class R4FlowTests(APITestCase):
    setUp=fixtures.R3FlowTests.setUp
    act=fixtures.R3FlowTests.act
    upload=fixtures.R3FlowTests.upload

    def test_exclusao_de_servico_exige_gestor_e_inativacao(self):
        servico = Servico.objects.create(nome='Coroa para excluir', valor=50)
        url = f'/api/servicos/{servico.pk}/'
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.client.delete(url).status_code, 409)
        self.assertEqual(self.client.patch(url, {'ativo': False}, format='json').status_code, 200)
        self.client.force_authenticate(self.cliente)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Servico.objects.filter(pk=servico.pk).exists())

    def test_servico_excluido_preserva_edicao_de_pedido_existente(self):
        servico = Servico.objects.create(
            nome='Protocolo clínico', tipo='ARCADA', valor=100, requer_implante=True
        )
        payload = {
            'nome_paciente': 'Paciente',
            'idade_paciente': 40,
            'tipo_servico': servico.nome,
            'itens_solicitados': [{'servico': servico.nome, 'alvos': ['SUPERIOR']}],
            'componentes_implante': json.dumps([{'dentes': [11], 'marcaModelo': 'Componente A'}]),
            'dentes_sem_implante': [12],
        }
        self.client.force_authenticate(self.cliente)
        criado = self.client.post('/api/pedidos/', payload, format='json')
        self.assertEqual(criado.status_code, 201, criado.data)
        self.client.force_authenticate(self.gestor)
        servico.ativo = False
        servico.save(update_fields=['ativo'])
        self.assertEqual(self.client.delete(f'/api/servicos/{servico.pk}/').status_code, 204)

        self.client.force_authenticate(self.cliente)
        editado = self.client.patch(
            f"/api/pedidos/{criado.data['id']}/",
            {**payload, 'updated_at': criado.data['updated_at'], 'observacoes': 'Dados revisados'},
            format='json',
        )
        self.assertEqual(editado.status_code, 200, editado.data)
        self.assertEqual(editado.data['valor_total'], criado.data['valor_total'])
        self.assertEqual(editado.data['itens'], criado.data['itens'])
        self.assertEqual(editado.data['componentes_implante'], criado.data['componentes_implante'])
        self.assertEqual(self.client.post('/api/pedidos/', payload, format='json').status_code, 400)

    def payload(self,**extra):
        return dict(nome_paciente='Paciente',idade_paciente=40,tipo_servico='Coroa',itens_solicitados=[{'servico':'Coroa','alvos':['11']}],**extra)

    def test_editar_e_enviar_arquivo_nao_atende_retrabalho(self):
        self.act('solicitar_retrabalho_cliente',{'motivo_retrabalho':'Confirme o componente'})
        self.client.force_authenticate(self.cliente)
        self.p.refresh_from_db()
        r=self.client.patch(f'/api/pedidos/{self.p.pk}/',{'updated_at':self.p.updated_at.isoformat(),'observacoes':'Corrigido'},format='json')
        self.assertEqual(r.status_code,200,r.data)
        self.assertEqual(self.upload('novo.stl').status_code,200)
        self.p.refresh_from_db();self.assertEqual(self.p.status,'RETRABALHO_CLIENTE')
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.client.get('/api/pedidos/consulta/',{'escopo':'producao','os':self.p.pk}).data['count'],0)
        self.assertEqual(self.client.get('/api/pedidos/consulta/',{'escopo':'todos','situacao':'RETRABALHO_CLIENTE','os':self.p.pk}).data['count'],1)
        self.client.force_authenticate(self.cliente)
        self.assertEqual(self.act('satisfazer_solicitacao',{'resposta':' '}).status_code,400)
        self.assertEqual(self.act('satisfazer_solicitacao',{'resposta':'Corrigido. O componente é modelo X.'}).status_code,200)
        self.p.refresh_from_db();self.assertEqual(self.p.status,'PENDENTE')

    def test_idade_obrigatoria_zero_valido(self):
        Servico.objects.create(nome='Coroa',tipo='ELEMENTO',valor=100)
        self.client.force_authenticate(self.cliente)
        data=self.payload();data.pop('idade_paciente')
        self.assertEqual(self.client.post('/api/pedidos/',data,format='json').status_code,400)
        data['idade_paciente']=None
        self.assertEqual(self.client.post('/api/pedidos/',data,format='json').status_code,400)
        data['idade_paciente']=0
        self.assertEqual(self.client.post('/api/pedidos/',data,format='json').status_code,201)

    def test_urgencia_nao_altera_orcamento_ou_previsao(self):
        Servico.objects.create(nome='Coroa',tipo='ELEMENTO',valor=100)
        self.client.force_authenticate(self.cliente)
        with patch('pedidos.api_views.timezone.now',return_value=datetime(2026,11,9,9,tzinfo=ZoneInfo('America/Sao_Paulo'))):
            normal=self.client.post('/api/pedidos/',self.payload(urgente=False),format='json')
            urgente=self.client.post('/api/pedidos/',self.payload(urgente=True),format='json')
        self.assertEqual(normal.status_code,201,normal.data);self.assertEqual(urgente.status_code,201,urgente.data)
        self.assertEqual(urgente.data['valor_total'],normal.data['valor_total'])
        self.assertEqual(urgente.data['prazo_original'],normal.data['prazo_original'])
        self.assertEqual(urgente.data['fator_urgencia'],1)
        quote=self.client.post('/api/pedidos/orcamento/',self.payload(urgente=True),format='json')
        self.assertNotIn('prazo_urgente',quote.data)

    def test_alternar_prioridade_preserva_cobranca_historica(self):
        self.p.valor_total=200;self.p.valor_base=100;self.p.fator_urgencia=2;self.p.save()
        self.client.force_authenticate(self.cliente)
        original=(self.p.valor_total,self.p.prazo_original,self.p.prazo_ajustado)
        for _ in range(2):
            self.assertEqual(self.act('alternar_urgencia').status_code,200)
            self.p.refresh_from_db();self.assertEqual((self.p.valor_total,self.p.prazo_original,self.p.prazo_ajustado),original)

    def test_datas_producao_nao_sao_datas_de_aprovacao(self):
        self.assertEqual(self.act('iniciar_producao').status_code,200)
        self.p.refresh_from_db();self.assertIsNotNone(self.p.data_inicio);self.assertIsNone(self.p.data_finalizacao)
        file=self.upload().data['id']
        self.assertEqual(self.act('finalizar_caso',{'arquivos_entrega':[file]}).status_code,200)
        self.p.refresh_from_db();self.assertIsNotNone(self.p.data_finalizacao);self.assertIsNone(self.p.data_conclusao)
        fim=self.p.data_finalizacao
        self.client.force_authenticate(self.gestor);self.assertEqual(self.act('aprovar_caso').status_code,200)
        self.p.refresh_from_db();self.assertEqual(self.p.data_finalizacao,fim);self.assertIsNotNone(self.p.data_conclusao)

    def test_implantes_por_grupo_e_sem_implante_persistem(self):
        Servico.objects.create(nome='Implante',tipo='ELEMENTO',valor=100,requer_implante=True)
        self.client.force_authenticate(self.cliente)
        data=self.payload();data['itens_solicitados']=[{'servico':'Implante','alvos':['11','12','13']}]
        data['componentes_implante']=json.dumps([{'dentes':[11,12],'marcaModelo':'Mesmo componente'}]);data['dentes_sem_implante']=[13]
        r=self.client.post('/api/pedidos/',data,format='json');self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(r.data['dentes_sem_implante'],[13])
        data['dentes_sem_implante']=[]
        self.assertEqual(self.client.post('/api/pedidos/',data,format='json').status_code,400)
        data['dentes_sem_implante']=[11,13]
        self.assertEqual(self.client.post('/api/pedidos/',data,format='json').status_code,400)

    def test_implantes_arcada_sem_exigir_cisos_artificiais(self):
        Servico.objects.create(nome='Protocolo',tipo='ARCADA',valor=100,requer_implante=True)
        self.client.force_authenticate(self.cliente)
        data=self.payload();data['itens_solicitados']=[{'servico':'Protocolo','alvos':['SUPERIOR']}]
        data['componentes_implante']=json.dumps([{'dentes':[11,12],'marcaModelo':'Componente A'}]);data['dentes_sem_implante']=[13,14,15,16,17,21,22,23,24,25,26,27]
        r=self.client.post('/api/pedidos/',data,format='json');self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(r.data['dentes'],'');self.assertEqual(r.data['valor_total'],'100.00')

    def test_filtros_com_sem_processador_exclusivos(self):
        self.client.force_authenticate(self.gestor)
        for value,count in [('true',0),('false',1)]:
            r=self.client.get('/api/pedidos/consulta/',{'escopo':'producao','sem_operador':value,'os':self.p.pk})
            self.assertEqual(r.data['count'],count)
