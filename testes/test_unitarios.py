import pytest
from modelos.paciente import Paciente
from datetime import datetime
from modelos.agenda import Agenda
from modelos.medico import Medico
from modelos.consulta import Consulta
from modelos.planoSaude import PlanoSaude
from servicos.servicoPlanoSaude import ServicoPlanoSaude

@pytest.mark.parametrize(
    "nome, cpf, telefone, email, esperado",
    [
        ("Ana Teste", "12345678909", "83900000000", "ana@example.com", True),

        ("", "12345678909", "83900000000", "ana@example.com", False),

        ("Ana Teste", "1234567890", "83900000000", "ana@example.com", False),

        ("Ana Teste", "123456789012", "83900000000", "ana@example.com", False),

        ("Ana Teste", "1234567890A", "83900000000", "ana@example.com", False),

        ("Ana Teste", "12345678909", "", "ana@example.com", False),

        ("Ana Teste", "12345678909", "83900000000", "anaexample.com", False)
    ],
    ids=[
        "dados-validos",
        "nome-vazio",
        "cpf-10-digitos",
        "cpf-12-digitos",
        "cpf-com-letra",
        "telefone-vazio",
        "email-invalido"
    ]
)
def test_validarDadosPaciente(nome, cpf, telefone, email, esperado):
    paciente = Paciente(1, nome, cpf, telefone, email)

    assert paciente.validarDados() == esperado

@pytest.fixture
def agenda():
    return Agenda([
        datetime(2030, 12, 10, 9, 0),
        datetime(2030, 12, 10, 10, 0)
    ])

def test_reservarHorarioDisponivel(agenda):
    horario = datetime(2030, 12, 10, 9, 0)

    assert agenda.reservarHorario(horario) is True
    assert agenda.verificarDisponibilidade(horario) is False
    assert horario in agenda.horariosReservados

def test_reservarHorarioOcupado(agenda):
    horario = datetime(2030, 12, 10, 9, 0)
    agenda.reservarHorario(horario)

    assert agenda.reservarHorario(horario) is False
    assert agenda.horariosReservados.count(horario) == 1

def test_reservarHorarioInexistente(agenda):
    horario = datetime(2030, 12, 10, 14, 0)

    assert agenda.reservarHorario(horario) is False
    assert horario not in agenda.horariosReservados

def test_liberarHorarioReservado(agenda):
    horario = datetime(2030, 12, 10, 9, 0)
    agenda.reservarHorario(horario)

    assert agenda.liberarHorario(horario) is True
    assert agenda.verificarDisponibilidade(horario) is True
    assert horario not in agenda.horariosReservados

def test_liberarHorarioNaoReservado(agenda):
    horario = datetime(2030, 12, 10, 9, 0)

    assert agenda.liberarHorario(horario) is False
    assert agenda.horariosDisponiveis.count(horario) == 1

def test_listarHorariosDisponiveis(agenda):
    horario = datetime(2030, 12, 10, 9, 0)
    agenda.reservarHorario(horario)

    assert agenda.listarDisponiveis() == [
        datetime(2030, 12, 10, 10, 0)
    ]

@pytest.fixture
def consulta(agenda):
    paciente = Paciente(
        1, "Ana Teste", "12345678909", "83900000000", "ana@example.com"
    )

    medico = Medico(
        1, "Carlos Teste", "12345", "Cardiologia", agenda
    )

    return Consulta( 
        1, paciente, medico, datetime(2030, 12, 10, 9, 0), "Particular"
    )

def test_cancelarConsultaAtiva(consulta):
    assert consulta.cancelar() is True
    assert consulta.status == "Cancelada"

def test_cancelarConsultaCancelada(consulta):
    consulta.cancelar()

    assert consulta.cancelar() is False
    assert consulta.status == "Cancelada"

def test_cancelarConsultaConcluida(consulta):
    consulta.concluir()

    assert consulta.cancelar() is False
    assert consulta.status == "Concluída"

def test_reagendarConsultaAtiva(consulta):
    novoHorario = datetime(2030, 12, 10, 10, 0)

    assert consulta.reagendar(novoHorario) is True
    assert consulta.horario == novoHorario
    assert consulta.status == "Agendada"

def test_reagendarConsultaCancelada(consulta):
    consulta.cancelar()
    horarioOriginal = consulta.horario
    novoHorario = datetime(2030, 12, 10, 10, 0)

    assert consulta.reagendar(novoHorario) is False
    assert consulta.horario == horarioOriginal

def test_reagendarConsultaConcluida(consulta):
    consulta.concluir()
    horarioOriginal = consulta.horario
    novoHorario = datetime(2030, 12, 10, 10, 0)

    assert consulta.reagendar(novoHorario) is False
    assert consulta.horario == horarioOriginal

def test_concluirConsultaAtiva(consulta):
    assert consulta.concluir() is True
    assert consulta.status == "Concluída"

@pytest.mark.parametrize(
    "ativo, cobertura, elegivel, esperado",
    [
        (True, True, True, True),
        (True, True, False, False),
        (True, False, True, False),
        (True, False, False, False),
        (False, True, True, False),
        (False, True, False, False),
        (False, False, True, False),
        (False, False, False, False)
    ],
    ids=[
        "plano-valido",
        "paciente-nao-elegivel",
        "sem-cobertura",
        "sem-cobertura-e-inelegivel",
        "plano-inativo",
        "inativo-e-inelegivel",
        "inativo-e-sem-cobertura",
        "todas-condicoes-invalidas"
    ]
)
def test_validarPlanoSaude(ativo, cobertura, elegivel, esperado):
    especialidades = ["Cardiologia"] if cobertura else ["Dermatologia"]

    plano = PlanoSaude(
        "001", "Plano Teste", ativo,
        especialidades, elegivel
    )

    servico = ServicoPlanoSaude()

    assert servico.validarPlano(plano, "Cardiologia") == esperado

def test_lerHorarioComEspacos(monkeypatch):
    from main import lerHorario

    monkeypatch.setattr(
        "builtins.input",
        lambda mensagem: "\t10/12/2030 10:00 "
    )

    assert lerHorario() == datetime(2030, 12, 10, 10, 0)