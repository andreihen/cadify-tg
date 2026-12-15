from decimal import Decimal
from django.test import override_settings
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase
from .models import Usuario, Pedido, Anexo, Historico_Pedidos, Notificacao, PreferenciasNotificacao


@override_settings(STORAGES={'default':{'BACKEND':'django.core.files.storage.memory.InMemoryStorage'},'staticfiles':{'BACKEND':'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class R3FlowTests(APITestCase):
    def setUp(self):
        self.cliente=Usuario.objects.create_user(username='cliente_r3',role='DENTISTA',cro='100')
        self.outro=Usuario.objects.create_user(username='cliente_outro_r3',role='DENTISTA',cro='101')
        self.operador=Usuario.objects.create_user(username='operador_r3',role='OPERADOR')
        self.operador2=Usuario.objects.create_user(username='operador2_r3',role='OPERADOR')
        self.gestor=Usuario.objects.create_user(username='gestor_r3',role='GESTOR')
        self.p=Pedido.objects.create(dentista=self.cliente,operador=self.operador,nome_paciente='Paciente R3',nome_doutor='Doutor teste',dentes='11',tipo_servico='Coroa',valor_base=100,valor_total=100)
        self.client.force_authenticate(self.operador)

    def act(self,name,extra=None,format='json'):
        self.p.refresh_from_db()
        return self.client.post(f'/api/pedidos/{self.p.pk}/{name}/',dict(updated_at=self.p.updated_at.isoformat(),**(extra or {})),format=format)

    def upload(self,name='projeto.rar'):
        return self.act('upload_anexo',{'arquivo':SimpleUploadedFile(name,b'conteudo de teste')},format='multipart')

    def test_gestor_recebe_lote_inicia_e_remove_inicio_sem_perder_dados(self):
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.client.post('/api/pedidos/atribuir_lote/',{'operador_id':self.gestor.pk,'pedidos':[{'id':self.p.pk,'updated_at':self.p.updated_at.isoformat()}]},format='json').status_code,200)
        self.assertEqual(self.act('iniciar_producao').status_code,200)
        file=self.upload().data['id']
        self.assertEqual(self.act('remover_inicio',{'motivo':'Aguardando orientação'}).status_code,200)
        self.p.refresh_from_db()
        self.assertEqual(self.p.status,'PENDENTE');self.assertEqual(self.p.operador_id,self.gestor.pk)
        self.assertTrue(Anexo.objects.filter(pk=file,retirado_em=None).exists())
        self.assertEqual(self.p.valor_total,Decimal('100'))
        self.assertTrue(self.p.historico.filter(detalhes_alteracao__contains='Início removido').exists())

    def test_remover_inicio_permissao_versao_e_estado(self):
        self.act('iniciar_producao')
        self.assertEqual(self.act('remover_inicio',{'motivo':'Teste'}).status_code,403)
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.client.post(f'/api/pedidos/{self.p.pk}/remover_inicio/',{'motivo':'Teste','updated_at':'2020-01-01T00:00:00Z'},format='json').status_code,409)
        self.assertEqual(self.act('remover_inicio',{'motivo':'Teste'}).status_code,200)
        self.assertEqual(self.act('remover_inicio',{'motivo':'Duplicado'}).status_code,409)

    def test_comentario_interno_tem_autoria_sem_divulgar_ao_cliente(self):
        self.assertEqual(self.act('comentar',{'texto':'Orientação interna'}).status_code,200)
        self.assertEqual(self.p.historico.get().usuario_id,self.operador.pk)
        self.assertFalse(Notificacao.objects.exists())
        self.client.force_authenticate(self.cliente)
        self.assertEqual(self.act('comentar',{'texto':'Texto'}).status_code,403)
        self.assertEqual(self.client.get(f'/api/pedidos/{self.p.pk}/historico/').status_code,403)
        self.client.force_authenticate(self.operador2)
        self.assertEqual(self.act('comentar',{'texto':'Texto'}).status_code,404)

    def test_formatos_variados_da_equipe_e_retirada_auditada(self):
        for filename in ['arquivo.rar','audio.mp3','video.mp4','foto.png','manual.pdf','arquivo.xyz']:
            r=self.upload(filename);self.assertEqual(r.status_code,200,r.data)
        self.assertEqual(self.p.anexos.count(),6)
        file=self.p.anexos.first()
        download=self.client.get(f'/api/pedidos/{self.p.pk}/arquivos/{file.pk}/')
        self.assertEqual(download.status_code,200);download.close()
        self.assertEqual(self.act('remover_anexo',{'anexo_id':file.pk,'motivo':'Versão substituída'}).status_code,200)
        file.refresh_from_db();self.assertEqual(file.retirado_por_id,self.operador.pk)
        self.assertTrue(file.arquivo.storage.exists(file.arquivo.name))
        self.assertEqual(self.p.anexos.count(),6)
        self.assertEqual(self.client.get(f'/api/pedidos/{self.p.pk}/arquivos/{file.pk}/').status_code,404)
        self.assertTrue(self.p.historico.filter(detalhes_alteracao__contains='Versão substituída').exists())

    def test_arquivos_validam_limite_permissao_estado_e_versao(self):
        with override_settings(MAX_UPLOAD_SIZE=2):
            self.assertEqual(self.upload().status_code,400)
        r=self.client.post(f'/api/pedidos/{self.p.pk}/upload_anexo/',{'arquivo':SimpleUploadedFile('t.rar',b'teste')},format='multipart')
        self.assertEqual(r.status_code,409)
        self.client.force_authenticate(self.operador2);self.assertEqual(self.upload().status_code,404)
        self.client.force_authenticate(self.operador);self.p.status='FINALIZADO';self.p.save()
        self.assertEqual(self.upload().status_code,409)

    def test_entrega_multipla_so_e_liberada_apos_gestor(self):
        self.act('iniciar_producao')
        ids=[self.upload('modelo.rar').data['id'],self.upload('referencia.pdf').data['id']]
        self.assertEqual(self.act('finalizar_caso',{'arquivos_entrega':ids}).status_code,200)
        self.p.refresh_from_db();self.assertIsNone(self.p.data_conclusao)
        self.assertFalse(Notificacao.objects.filter(usuario=self.cliente,tipo='aprovacao').exists())
        self.assertTrue(Notificacao.objects.filter(usuario=self.gestor,tipo='aprovacao').exists())
        self.client.force_authenticate(self.cliente)
        self.assertEqual(self.client.get(f'/api/pedidos/{self.p.pk}/').data['anexos'],[])
        self.assertEqual(self.client.get(f'/api/pedidos/{self.p.pk}/arquivos/{ids[0]}/').status_code,404)
        self.client.force_authenticate(self.gestor);self.assertEqual(self.act('aprovar_caso').status_code,200)
        self.client.force_authenticate(self.cliente)
        self.assertEqual(len(self.client.get(f'/api/pedidos/{self.p.pk}/').data['anexos']),2)
        response=self.client.get(f'/api/pedidos/{self.p.pk}/arquivos/{ids[0]}/');self.assertEqual(response.status_code,200);response.close()
        self.assertTrue(Notificacao.objects.filter(usuario=self.cliente,tipo='finalizacao').exists())

    def test_nao_entrega_arquivo_retirado_ou_de_outro_pedido(self):
        self.act('iniciar_producao');file=self.upload().data['id']
        self.act('remover_anexo',{'anexo_id':file,'motivo':'Substituir'})
        self.assertEqual(self.act('finalizar_caso',{'arquivos_entrega':[file]}).status_code,409)
        self.assertEqual(self.act('finalizar_caso',{'arquivos_entrega':['1']}).status_code,400)

    def test_arquivo_cliente_separado_e_retirada_pelo_gestor(self):
        self.client.force_authenticate(self.cliente);file=self.upload('cliente.stl').data['id']
        self.client.force_authenticate(self.gestor)
        own=self.upload('interno.rar').data['id']
        self.client.force_authenticate(self.cliente)
        data=self.client.get(f'/api/pedidos/{self.p.pk}/').data
        self.assertEqual([a['id'] for a in data['anexos']],[file]);self.assertEqual(data['anexos'][0]['origem'],'CLIENTE')
        self.assertEqual(self.act('remover_anexo',{'anexo_id':own}).status_code,404)
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.act('remover_anexo',{'anexo_id':file,'motivo':'Arquivo inválido'}).status_code,200)

    def test_fila_global_filtros_processador_doutor_e_ordenacao(self):
        self.client.force_authenticate(self.gestor)
        for i in range(45):Pedido.objects.create(dentista=self.cliente,operador=self.gestor,nome_paciente=f'Paciente {i}',nome_doutor='Doutor filtrado',dentes='11',tipo_servico='Coroa',valor_total=i,urgente=i%2==0)
        finished=Pedido.objects.create(dentista=self.cliente,nome_paciente='Em aprovação',dentes='11',tipo_servico='Coroa',status='EM_APROVACAO')
        query={'escopo':'producao','operador':self.gestor.pk,'doutor':'filtrado','ordenacao':'valor_desc'}
        r=self.client.get('/api/pedidos/consulta/',query);self.assertEqual(r.data['count'],45);self.assertEqual(Decimal(r.data['results'][0]['valor_total']),44)
        second=self.client.get('/api/pedidos/consulta/',dict(query,pagina=2));self.assertFalse(set(a['id'] for a in r.data['results'])&set(a['id'] for a in second.data['results']))
        self.assertNotIn(finished.pk,[a['id'] for a in self.client.get('/api/pedidos/consulta/',{'escopo':'producao'}).data['results']])
        self.client.force_authenticate(self.cliente)
        other=Pedido.objects.create(dentista=self.outro,nome_paciente='Privado',nome_doutor='Doutor secreto',dentes='11',tipo_servico='Coroa')
        self.assertEqual(self.client.get('/api/pedidos/consulta/',{'escopo':'todos','os':other.pk}).data['count'],0)

    def test_nome_doutor_salvo_sem_modificar_cliente(self):
        self.client.force_authenticate(self.cliente)
        r=self.act_for_update({'nome_doutor':'Dra. Ana'})
        self.assertEqual(r.status_code,200,r.data);self.p.refresh_from_db()
        self.assertEqual(self.p.nome_doutor,'Dra. Ana');self.assertEqual(self.p.dentista_id,self.cliente.pk)

    def act_for_update(self,data):
        return self.client.patch(f'/api/pedidos/{self.p.pk}/',dict(updated_at=self.p.updated_at.isoformat(),**data),format='json')

    def test_eventos_e_preferencias_por_perfil(self):
        for user,expected,unexpected in [(self.cliente,'finalizacao','aprovacao'),(self.gestor,'aprovacao','inicio'),(self.operador,'atribuicao','finalizacao')]:
            self.client.force_authenticate(user)
            prefs=self.client.get('/api/pedidos/preferencias_notificacoes/').data
            self.assertIn(expected,prefs['eventos']);self.assertNotIn(unexpected,prefs['eventos'])
            self.assertEqual(self.client.patch('/api/pedidos/preferencias_notificacoes/',{'eventos':{expected:'URGENTES'}},format='json').status_code,200)
            self.assertEqual(self.client.get('/api/pedidos/preferencias_notificacoes/').data['eventos'][expected],'URGENTES')
            self.assertEqual(self.client.patch('/api/pedidos/preferencias_notificacoes/',{'eventos':{unexpected:'TODAS'}},format='json').status_code,400)

    def test_tres_modos_por_evento_independentes(self):
        self.client.force_authenticate(self.cliente)
        self.client.patch('/api/pedidos/preferencias_notificacoes/',{'eventos':{'inicio':'NENHUMA','ajuste_cliente':'URGENTES','finalizacao':'TODAS'}},format='json')
        self.client.force_authenticate(self.operador)
        self.act('iniciar_producao');self.act('solicitar_retrabalho_cliente',{'motivo_retrabalho':'Confirmar'})
        self.assertFalse(Notificacao.objects.filter(usuario=self.cliente).exists())
        self.p.refresh_from_db();self.p.status='INICIADO';self.p.urgente=True;self.p.save()
        self.act('solicitar_retrabalho_cliente',{'motivo_retrabalho':'Confirmar urgente'})
        self.assertEqual(Notificacao.objects.filter(usuario=self.cliente,tipo='ajuste_cliente').count(),1)

    def test_marcar_todas_inclui_paginas_sem_alterar_outro_usuario(self):
        for i in range(121):
            event=Historico_Pedidos.objects.create(pedido=self.p,usuario=self.operador,status_anterior='PENDENTE',status_novo='INICIADO')
            Notificacao.objects.create(usuario=self.cliente,pedido=self.p,evento=event,tipo='inicio',mensagem='Teste')
            Notificacao.objects.create(usuario=self.gestor,pedido=self.p,evento=event,tipo='inicio',mensagem='Teste')
        self.client.force_authenticate(self.cliente)
        r=self.client.post('/api/pedidos/notificacoes/',{'todas':True},format='json');self.assertEqual(r.status_code,200);self.assertEqual(r.data['nao_lidas'],0)
        self.assertEqual(Notificacao.objects.filter(usuario=self.gestor,lido_em=None).count(),121)
        event=Historico_Pedidos.objects.create(pedido=self.p,status_novo='INICIADO')
        Notificacao.objects.create(usuario=self.cliente,pedido=self.p,evento=event,tipo='inicio',mensagem='Posterior')
        self.assertEqual(self.client.get('/api/pedidos/notificacoes/').data['nao_lidas'],1)
        self.assertEqual(self.client.get('/api/pedidos/notificacoes/',{'pagina':3}).data['pagina'],3)

    def test_reatribuicao_notifica_antigo_e_novo_responsavel(self):
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.act('atribuir_operador',{'operador_id':self.operador2.pk}).status_code,200)
        self.assertTrue(Notificacao.objects.filter(usuario=self.operador2,tipo='atribuicao').exists())
        self.client.force_authenticate(self.operador)
        r=self.client.get('/api/pedidos/notificacoes/')
        self.assertEqual(r.data['resultados'][0]['mensagem'],'Esta ID foi retirada da sua fila.');self.assertFalse(r.data['resultados'][0]['acesso'])
        self.assertEqual(self.client.get(f'/api/pedidos/{self.p.pk}/').status_code,404)

    def test_cancelamento_direto_gestor_auditado_sem_alterar_preco(self):
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.act('cancelar_gestor',{'motivo':'Duplicado'}).status_code,200)
        self.p.refresh_from_db();self.assertEqual(self.p.status,'CANCELADO');self.assertEqual(self.p.valor_total,100)
        self.assertTrue(self.p.cancelamentos.filter(estado='ACEITO',decisor=self.gestor).exists())
        self.assertTrue(Notificacao.objects.filter(usuario=self.cliente,tipo='cancelamento').exists())
        self.assertEqual(self.act('cancelar_gestor',{'motivo':'Duplicado'}).status_code,409)

    def test_retirar_ultima_entrega_impede_aprovacao_vazia(self):
        self.act('iniciar_producao');file=self.upload().data['id']
        self.assertEqual(self.act('finalizar_caso',{'arquivos_entrega':[file]}).status_code,200)
        self.client.force_authenticate(self.gestor)
        self.assertEqual(self.act('remover_anexo',{'anexo_id':file,'motivo':'Entrega incorreta'}).status_code,200)
        self.assertEqual(self.act('aprovar_caso').status_code,409)
        self.p.refresh_from_db();self.assertEqual(self.p.status,'EM_APROVACAO')
