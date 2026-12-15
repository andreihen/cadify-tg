"""Banco de demonstração com dados fictícios para as capturas do TG.
Usuários de teste (senha de teste local): gestor.demo, operador.demo, operador2.demo, cliente.demo, cliente2.demo
Senha: DemoCadify2026
"""
import os, sys, json, django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())
os.environ["DJANGO_SETTINGS_MODULE"] = "shots_settings"
django.setup()
from django.core.management import call_command
call_command("migrate", verbosity=0)
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient
from pedidos.models import Usuario, Servico, Pedido

PW = "DemoCadify2026"
def user(u, role, first, last="", **kw):
    obj = Usuario.objects.create_user(username=u, password=PW, role=role, first_name=first, last_name=last, email=f"{u}@exemplo.test", **kw)
    return obj
gestor = user("gestor.demo", "GESTOR", "Helena", "Prado")
op1 = user("operador.demo", "OPERADOR", "Rafael", "Moura")
op2 = user("operador2.demo", "OPERADOR", "Camila", "Teixeira")
cli1 = user("cliente.demo", "DENTISTA", "Clínica Sorriso Franca", cro="00001-SP")
cli2 = user("cliente2.demo", "DENTISTA", "Odonto Vida", cro="00002-SP")
for f in ("cadastro_confirmado",):
    for u in (cli1, cli2):
        if hasattr(u, f): setattr(u, f, True); u.save()

for nome, tipo, valor, impl in [("Coroa Total Zircônia", "ELEMENTO", "180.00", False),
                                 ("Coroa sobre Implante", "ELEMENTO", "220.00", True),
                                 ("Faceta", "ELEMENTO", "150.00", False),
                                 ("Protocolo", "ARCADA", "650.00", True),
                                 ("Placa Miorrelaxante", "ARCADA", "200.00", False),
                                 ("Planejamento Digital", "BOCA", "300.00", False)]:
    Servico.objects.create(nome=nome, tipo=tipo, valor=valor, requer_implante=impl)

c = APIClient()
def as_(u): c.force_authenticate(user=u)
def ver(pid): return Pedido.objects.get(pk=pid).updated_at.isoformat().replace("+00:00", "Z")
def ok(r):
    assert r.status_code in (200, 201), (r.status_code, getattr(r, "data", r.content))
    return r

def novo(cli, paciente, idade, sexo, dentes, servico, doutor, urgente=False, obs=""):
    as_(cli)
    el = {d: [servico] for d in dentes}
    r = ok(c.post("/api/pedidos/", {"nome_paciente": paciente, "idade_paciente": idade, "sexo": sexo,
             "dentes": ",".join(dentes), "elementos": json.dumps(el), "tipo_servico": servico,
             "nome_doutor": doutor, "observacoes": obs, "urgente": urgente, "cor": "A2",
             **({"componentes_implante": json.dumps([{"dentes": [int(d) for d in dentes], "marcaModelo": "Componente cone morse 3,5 x 11"}])} if "Implante" in servico else {})}, format="json"))
    pid = r.data["id"]
    stl = SimpleUploadedFile("escaneamento_intraoral.stl", b"solid demo\nendsolid demo")
    ok(c.post(f"/api/pedidos/{pid}/upload_anexo/", {"arquivo": stl, "descricao": "Escaneamento intraoral"}, format="multipart"))
    return pid

def atribuir(pid, op): as_(gestor); ok(c.post(f"/api/pedidos/{pid}/atribuir_operador/", {"operador_id": op.id, "updated_at": ver(pid)}, format="json"))
def iniciar(pid, op): as_(op); ok(c.post(f"/api/pedidos/{pid}/iniciar_producao/", {"updated_at": ver(pid)}, format="json"))
def finalizar(pid, op):
    as_(op); f = SimpleUploadedFile("projeto_final.stl", b"solid entrega\nendsolid entrega")
    ok(c.post(f"/api/pedidos/{pid}/finalizar_caso/", {"arquivo_entregavel": f, "updated_at": ver(pid)}, format="multipart"))
def aprovar(pid): as_(gestor); ok(c.post(f"/api/pedidos/{pid}/aprovar_caso/", {"updated_at": ver(pid)}, format="json"))

casos = [
    (cli1, "Ana Beatriz Lopes", 34, "F", ["11", "21"], "Faceta", "Dra. Paula Reis"),
    (cli1, "Carlos Eduardo Nunes", 58, "M", ["36"], "Coroa sobre Implante", "Dr. Marcos Lima"),
    (cli2, "Fernanda Ribeiro", 45, "F", ["14"], "Coroa Total Zircônia", "Dr. João Batista"),
    (cli2, "Gustavo Almeida", 62, "M", ["46"], "Coroa Total Zircônia", "Dra. Lúcia Freitas"),
    (cli1, "Isabela Martins", 29, "F", ["12"], "Faceta", "Dra. Paula Reis"),
    (cli2, "José Henrique Dias", 71, "M", ["26"], "Coroa sobre Implante", "Dr. João Batista"),
    (cli1, "Larissa Campos", 39, "F", ["15"], "Coroa Total Zircônia", "Dr. Marcos Lima"),
    (cli2, "Marcelo Vieira", 50, "M", ["24"], "Coroa Total Zircônia", "Dra. Lúcia Freitas"),
    (cli1, "Natália Souza", 27, "F", ["22"], "Faceta", "Dra. Paula Reis"),
    (cli2, "Otávio Pereira", 66, "M", ["45"], "Coroa Total Zircônia", "Dr. João Batista"),
    (cli1, "Patrícia Gomes", 41, "F", ["37"], "Coroa Total Zircônia", "Dr. Marcos Lima"),
    (cli2, "Ricardo Fonseca", 55, "M", ["16"], "Coroa Total Zircônia", "Dra. Lúcia Freitas"),
]
ids = [novo(*cs, urgente=(i in (1, 7)), obs="Paciente prefere cor natural." if i == 0 else "") for i, cs in enumerate(casos)]

# finalizados
for pid, op in [(ids[0], op1), (ids[2], op2), (ids[4], op1)]:
    atribuir(pid, op); iniciar(pid, op); finalizar(pid, op); aprovar(pid)
# em aprovação
for pid, op in [(ids[1], op1), (ids[3], op2)]:
    atribuir(pid, op); iniciar(pid, op); finalizar(pid, op)
# em produção
for pid, op in [(ids[5], op1), (ids[6], op2)]:
    atribuir(pid, op); iniciar(pid, op)
# retrabalho do operador (gestor devolve)
atribuir(ids[7], op1); iniciar(ids[7], op1); finalizar(ids[7], op1)
as_(gestor); ok(c.post(f"/api/pedidos/{ids[7]}/solicitar_retrabalho/", {"motivo_retrabalho": "Ajustar o ponto de contato com o elemento 25.", "updated_at": ver(ids[7])}, format="json"))
# aguardando cliente
atribuir(ids[8], op2); iniciar(ids[8], op2)
as_(op2); ok(c.post(f"/api/pedidos/{ids[8]}/solicitar_retrabalho_cliente/", {"motivo_retrabalho": "Enviar o registro de mordida para definir a altura da faceta.", "updated_at": ver(ids[8])}, format="json"))
# atribuído, pendente
atribuir(ids[9], op1)
# ids[10], ids[11] pendentes sem responsável
print("ok", ids)
