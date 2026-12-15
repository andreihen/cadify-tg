from rest_framework import serializers
import json
from .models import Usuario, Pedido, Anexo, Historico_Pedidos, Configuracao, DiaExcecao, Servico

VALID_TEETH = {
    str(quadrant * 10 + tooth)
    for quadrant in range(1, 5)
    for tooth in range(1, 9)
}

class UsuarioSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Usuario
        fields = ['id', 'username', 'email', 'password', 'role', 'telefone', 'cro', 'is_active', 'cadastro_confirmado', 'esta_arquivado', 'first_name', 'is_superuser']
        read_only_fields = ['is_superuser']

    def validate(self, data):
        if self.instance is None:
            role = data.get('role', Usuario._meta.get_field('role').get_default())
        else:
            role = self.instance.role
        cro = data.get('cro', getattr(self.instance, 'cro', None))
        if role == 'DENTISTA' and not str(cro or '').strip():
            raise serializers.ValidationError({'cro': 'O registro do CRO é obrigatório para criar contas de dentistas.'})
        if self.instance is None and not data.get('password'):
            raise serializers.ValidationError({'password': 'A senha é obrigatória para novos usuários.'})
        if data.get('password'):
            self._validar_senha(data)
        return data

    def _validar_senha(self, data):
        """Aplica AUTH_PASSWORD_VALIDATORS (tamanho, senhas comuns, só números e semelhança com os dados do usuário)."""
        from django.contrib.auth.password_validation import validate_password
        from django.core.exceptions import ValidationError as DjangoValidationError
        candidato = self.instance or Usuario(**{
            campo: data[campo] for campo in ('username', 'email', 'first_name') if campo in data
        })
        try:
            validate_password(data['password'], user=candidato)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': list(exc.messages)})

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = Usuario(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        
        user.cadastro_confirmado = True
        if user.role == 'ADMIN':
            user.is_superuser = True
            user.is_staff = True
        user.save()
        return user

    def update(self, instance, validated_data):
        # Garantir que a role nunca seja alterada após a criação
        validated_data.pop('role', None)
        
        password = validated_data.pop('password', None)
        if password:
            instance.set_password(password)
        return super().update(instance, validated_data)

class ServicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Servico
        fields = '__all__'

    def validate_valor(self, valor):
        if valor < 0:
            raise serializers.ValidationError('O valor do serviço deve ser zero ou positivo.')
        return valor

class AnexoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Anexo
        fields = '__all__'
        read_only_fields = ['pedido', 'uploaded_at']

class HistoricoPedidoSerializer(serializers.ModelSerializer):
    usuario_nome = serializers.SerializerMethodField()

    def get_usuario_nome(self, obj):
        if obj.usuario:
            if obj.usuario.first_name:
                return obj.usuario.first_name
            return obj.usuario.username
        return "Sistema"
    
    class Meta:
        model = Historico_Pedidos
        fields = '__all__'

class PedidoSerializer(serializers.ModelSerializer):
    def to_representation(self, obj):
        data = super().to_representation(obj)
        request = self.context.get('request')
        if request and request.user.role == 'DENTISTA' and obj.status != 'FINALIZADO':
            data['arquivo_entregavel'] = None
        return data

    dentes = serializers.CharField(required=False, allow_blank=True)
    valor_confirmado = serializers.DecimalField(max_digits=12, decimal_places=2, write_only=True, required=False)
    itens_solicitados = serializers.ListField(child=serializers.DictField(), write_only=True, required=False, allow_empty=False)
    limite_arquivo = serializers.SerializerMethodField()
    def get_limite_arquivo(self,obj):
        from django.conf import settings
        return settings.MAX_UPLOAD_SIZE

    codigo = serializers.CharField(read_only=True)
    cancelamentos = serializers.SerializerMethodField()
    itens = serializers.SerializerMethodField()

    def get_cancelamentos(self,obj):
        return [dict(id=c.pk,motivo=c.motivo,estado=c.estado,criado_em=c.criado_em,decidido_em=c.decidido_em,justificativa=c.justificativa) for c in sorted(obj.cancelamentos.all(),key=lambda c:c.criado_em,reverse=True)[:10]]

    origem = serializers.PrimaryKeyRelatedField(queryset=Pedido.objects.all(), required=False, allow_null=True)

    def get_itens(self, obj):
        return [dict(servico=i.servico,abrangencia=i.abrangencia,alvos=i.alvos,quantidade=i.quantidade,valor_unitario=i.valor_unitario) for i in obj.itens.all()]

    def validate_origem(self, origem):
        if self.instance and origem != self.instance.origem:
            raise serializers.ValidationError('O vínculo de origem não pode ser alterado.')
        if origem and self.instance is None:
            raise serializers.ValidationError('Novas complementares estão desabilitadas.')
        return origem

    pendencia_cliente = serializers.SerializerMethodField()
    anexos = serializers.SerializerMethodField()

    def get_anexos(self,obj):
        from pathlib import Path
        user = self.context['request'].user if self.context.get('request') else None
        anexos = obj.anexos.all()
        if user and user.role == 'DENTISTA' and not user.is_superuser:
            anexos = [a for a in anexos if not a.retirado_em and (a.origem=='CLIENTE' or (a.entrega and obj.status=='FINALIZADO'))]
        return [dict(id=a.id,arquivo=f'/api/pedidos/{obj.pk}/arquivos/{a.id}/',nome=Path(a.arquivo.name).name,descricao=a.descricao,origem=a.origem,autor=a.autor.first_name or a.autor.username if a.autor else 'Registro anterior',tamanho=a.tamanho,uploaded_at=a.uploaded_at,entrega=a.entrega,retirado_em=a.retirado_em,motivo_retirada=a.motivo_retirada) for a in anexos]

    dentista_nome = serializers.SerializerMethodField()
    operador_nome = serializers.SerializerMethodField()

    def get_pendencia_cliente(self, obj):
        if obj.status != 'RETRABALHO_CLIENTE':
            return None
        if hasattr(obj, 'motivo_cliente'):
            return obj.motivo_cliente
        return obj.historico.filter(status_novo='RETRABALHO_CLIENTE').exclude(status_anterior='RETRABALHO_CLIENTE').order_by('-data_transicao', '-id').values_list('motivo_retrabalho', flat=True).first()

    def get_dentista_nome(self, obj):
        if obj.dentista.first_name:
            return obj.dentista.first_name
        return obj.dentista.username

    def get_operador_nome(self, obj):
        if obj.operador:
            if obj.operador.first_name:
                return obj.operador.first_name
            return obj.operador.username
        return None


    class Meta:
        model = Pedido
        fields = '__all__'
        read_only_fields = ['dentista', 'data_criacao', 'data_inicio', 'data_finalizacao', 'data_conclusao', 'status', 'operador', 'updated_at', 'prazo_original', 'prazo_ajustado', 'valor_total', 'itens_cobranca', 'raiz', 'sequencia', 'valor_base', 'fator_urgencia']

    def validate_elementos(self, value):
        try:
            elementos = json.loads(value) if isinstance(value, str) else value
        except (TypeError, ValueError, json.JSONDecodeError):
            raise serializers.ValidationError('O odontograma deve ser um JSON válido.')

        if not isinstance(elementos, dict) or not elementos:
            raise serializers.ValidationError('Selecione ao menos um dente e um serviço no odontograma.')

        invalid_teeth = sorted(str(tooth) for tooth in elementos if str(tooth) not in VALID_TEETH)
        if invalid_teeth:
            raise serializers.ValidationError(
                f"Numeração dentária inválida: {', '.join(invalid_teeth)}."
            )

        for tooth, services in elementos.items():
            if isinstance(services, str):
                services = [services]
            if not isinstance(services, list) or not services or any(not isinstance(service, str) or not service.strip() for service in services):
                raise serializers.ValidationError(f'O dente {tooth} precisa ter ao menos um serviço.')

        return json.dumps(elementos, ensure_ascii=False)

    def validate_componentes_implante(self, value):
        if value in (None, '', '[]'):
            return None
        try:
            componentes = json.loads(value) if isinstance(value, str) else value
        except (TypeError, ValueError, json.JSONDecodeError):
            raise serializers.ValidationError('Os componentes de implante devem formar um JSON válido.')
        if not isinstance(componentes, list):
            raise serializers.ValidationError('Os componentes de implante devem ser uma lista.')
        for componente in componentes:
            if not isinstance(componente, dict) or not isinstance(componente.get('dentes'), list):
                raise serializers.ValidationError('Cada componente deve informar uma lista de dentes.')
            if not str(componente.get('marcaModelo', '')).strip():
                raise serializers.ValidationError('Informe a marca/modelo de cada componente de implante.')
        return json.dumps(componentes, ensure_ascii=False)

    def validate(self, data):
        data = super().validate(data)
        if self.instance is None and data.get('idade_paciente') is None:
            raise serializers.ValidationError({'idade_paciente':'Informe a idade do paciente.'})
        if 'idade_paciente' in data and data['idade_paciente'] is None:
            raise serializers.ValidationError({'idade_paciente':'A idade do paciente é obrigatória.'})
        elementos_raw = data.get('elementos', getattr(self.instance, 'elementos', '{}'))
        try:
            elementos = json.loads(elementos_raw) if isinstance(elementos_raw, str) else elementos_raw
        except (TypeError, ValueError, json.JSONDecodeError):
            elementos = {}
        if data.get('itens_solicitados'):
            from .billing import snapshot_itens
            snapshot = snapshot_itens(data['itens_solicitados'], self.instance.itens_cobranca if self.instance else None)
            mapa = {}
            for item in snapshot['itens_cobranca']:
                if item['tipo'] == 'ELEMENTO':
                    for d in item['alvos']: mapa.setdefault(d, []).append(item['servico'])
            data['elementos'] = json.dumps(mapa)
            data['dentes'] = ', '.join(sorted(mapa, key=int))
            data['tipo_servico'] = ', '.join(i['servico'] for i in snapshot['itens_cobranca'])
        elif not elementos and self.instance is None:
            raise serializers.ValidationError('Selecione pelo menos um serviço.')
        elif elementos:
            data['dentes'] = ', '.join(sorted(elementos.keys(), key=int))
        if self.instance is None or any(key in self.initial_data for key in ['itens_solicitados','elementos','componentes_implante','dentes_sem_implante']):
            mapa=json.loads(data.get('elementos',getattr(self.instance,'elementos','{}')))
            catalogo={s.nome:s for s in Servico.objects.all()}
            elegiveis={int(d) for d,nomes in mapa.items() if any((catalogo[n].requer_implante if n in catalogo else 'Sobre Implante' in n) for n in ([nomes] if isinstance(nomes,str) else nomes))}
            globais=set()
            linhas=snapshot['itens_cobranca'] if data.get('itens_solicitados') else getattr(self.instance,'itens_cobranca',[])
            for item in linhas:
                if item['servico'] in catalogo and catalogo[item['servico']].requer_implante and item['tipo']!='ELEMENTO':
                    globais.update(int(d) for d in VALID_TEETH if item['tipo']=='BOCA' or ('SUPERIOR' if int(d)<30 else 'INFERIOR') in item.get('alvos',[]))
            permitidos=elegiveis|globais
            if self.instance:
                # Permite conservar a classificação clínica de itens que saíram do catálogo.
                try:
                    grupos_anteriores = json.loads(self.instance.componentes_implante or '[]')
                except ValueError:
                    grupos_anteriores = []
                if not isinstance(grupos_anteriores, list):
                    grupos_anteriores = []
                dentes_registrados = set(self.instance.dentes_sem_implante or [])
                for grupo in grupos_anteriores:
                    if isinstance(grupo, dict) and isinstance(grupo.get('dentes'), list):
                        dentes_registrados.update(d for d in grupo['dentes'] if type(d) is int)
                for item in linhas:
                    if item['servico'] in catalogo:
                        continue
                    alvos = item.get('alvos', [])
                    if item['tipo'] == 'ELEMENTO':
                        permitidos.update(d for d in dentes_registrados if str(d) in alvos)
                    else:
                        permitidos.update(
                            d for d in dentes_registrados
                            if item['tipo'] == 'BOCA' or ('SUPERIOR' if d < 30 else 'INFERIOR') in alvos
                        )
            sem=data.get('dentes_sem_implante',getattr(self.instance,'dentes_sem_implante',[]))
            if not isinstance(sem,list) or any(type(d) is not int or str(d) not in VALID_TEETH or d not in permitidos for d in sem):
                raise serializers.ValidationError({'dentes_sem_implante':'Selecione apenas elementos válidos do serviço sobre implante.'})
            raw=data.get('componentes_implante',getattr(self.instance,'componentes_implante',None))
            comps=json.loads(raw) if raw else []
            usados=[]
            for c in comps:
                if any(type(d) is not int or d not in permitidos or d in sem for d in c['dentes']):
                    raise serializers.ValidationError({'componentes_implante':'Um componente contém elementos inválidos ou sem implante.'})
                usados.extend(c['dentes'])
            if len(usados)!=len(set(usados)) or not (elegiveis-set(sem)).issubset(set(usados)) or (globais and not (set(usados)|set(sem))):
                raise serializers.ValidationError({'componentes_implante':'Defina o componente de cada implante ou marque o elemento como sem implante.'})
        return data

class ConfiguracaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Configuracao
        fields = ['inicio_expediente', 'fim_expediente']

    def validate(self, data):
        data = super().validate(data)
        inicio = data.get('inicio_expediente', getattr(self.instance, 'inicio_expediente', None))
        fim = data.get('fim_expediente', getattr(self.instance, 'fim_expediente', None))
        if inicio and fim and inicio >= fim:
            raise serializers.ValidationError({'fim_expediente': 'O fim do expediente deve ser posterior ao início.'})
        return data

class DiaExcecaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiaExcecao
        fields = '__all__'
