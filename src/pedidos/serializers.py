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
        role = data.get('role', getattr(self.instance, 'role', None))
        cro = data.get('cro', getattr(self.instance, 'cro', None))
        if role == 'DENTISTA' and not str(cro or '').strip():
            raise serializers.ValidationError({'cro': 'O registro do CRO é obrigatório para criar contas de dentistas.'})
        if self.instance is None and not data.get('password'):
            raise serializers.ValidationError({'password': 'A senha é obrigatória para novos usuários.'})
        return data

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
    anexos = AnexoSerializer(many=True, read_only=True)
    dentista_nome = serializers.SerializerMethodField()
    operador_nome = serializers.SerializerMethodField()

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
        read_only_fields = ['dentista', 'data_criacao', 'data_conclusao', 'status', 'operador', 'updated_at', 'prazo_original', 'prazo_ajustado']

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
            if not isinstance(services, list) or not any(str(service).strip() for service in services):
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
        elementos_raw = data.get('elementos', getattr(self.instance, 'elementos', '{}'))
        try:
            elementos = json.loads(elementos_raw) if isinstance(elementos_raw, str) else elementos_raw
        except (TypeError, ValueError, json.JSONDecodeError):
            elementos = {}
        if elementos:
            data['dentes'] = ', '.join(sorted(elementos.keys(), key=int))
        return data

class ConfiguracaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Configuracao
        fields = ['inicio_expediente', 'fim_expediente', 'prazo_urgencia']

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
