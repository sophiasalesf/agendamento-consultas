import pytest
from datetime import datetime

from modelos.paciente import Paciente
from modelos.agenda import Agenda
from modelos.medico import Medico
from modelos.planoSaude import PlanoSaude
from servicos.servicoPlanoSaude import ServicoPlanoSaude
from servicos.servicoAgendamento import ServicoAgendamento

@pytest.fixture
def paciente():
    return Paciente(
        1, "Ana Teste", "12345678909",  "83900000000", "ana@example.com"
    )

@pytest.fixture
def medico():
    agenda = Agenda([
        datetime(2030, 12, 10, 9, 0),
        datetime(2030, 12, 10, 10, 0)
    ])

    return Medico(
        1, "Carlos Teste", "12345", "Cardiologia", agenda
    )

@pytest.fixture
def plano():
    return PlanoSaude(
        "001", "Plano Teste", True, ["Cardiologia"], True
    )

@pytest.fixture
def sistema(medico):
    return ServicoAgendamento(
        [medico], ServicoPlanoSaude()
    )

def test_agendarConsultaParticular(sistema, paciente, medico):
    horario = datetime(2030, 12, 10, 9, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horario, "Particular"
    )

    assert consulta.status == "Agendada"
    assert consulta.tipoAtendimento == "Particular"
    assert consulta.horario == horario
    assert consulta in sistema.listarConsultas()
    assert medico.agenda.verificarDisponibilidade(horario) is False

def test_agendarConsultaPorPlano(sistema, paciente, medico, plano):
    horario = datetime(2030, 12, 10, 10, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horario, "Plano de saúde", plano
    )

    assert consulta.status == "Agendada"
    assert consulta.plano == plano
    assert consulta in sistema.listarConsultas()
    assert horario in medico.agenda.horariosReservados

def test_agendarPacienteInvalido(sistema, paciente, medico):
    paciente.nome = ""
    horario = datetime(2030, 12, 10, 9, 0)

    with pytest.raises(ValueError, match="Dados do paciente inválidos"):
        sistema.agendarConsulta(
            paciente, medico, horario, "Particular"
        )

    assert sistema.listarConsultas() == []
    assert medico.agenda.verificarDisponibilidade(horario) is True

def test_agendarHorarioReservado(sistema, paciente, medico):
    horario = datetime(2030, 12, 10, 9, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horario, "Particular"
    )

    with pytest.raises(ValueError, match="Horário indisponível"):
        sistema.agendarConsulta(
            paciente, medico, horario, "Particular"
        )

    assert sistema.listarConsultas() == [consulta]
    assert consulta.status == "Agendada"
    assert consulta.horario == horario
    assert medico.agenda.horariosReservados == [horario]

def test_agendarHorarioInexistente(sistema, paciente, medico):
    horario = datetime(2030, 12, 10, 14, 0)
    horariosOriginais = medico.consultarDisponibilidade()

    with pytest.raises(ValueError, match="Horário indisponível"):
        sistema.agendarConsulta(
            paciente, medico, horario, "Particular"
        )

    assert sistema.listarConsultas() == []
    assert medico.consultarDisponibilidade() == horariosOriginais

def test_agendarPlanoInvalido(sistema, paciente, medico, plano):
    plano.ativo = False
    horario = datetime(2030, 12, 10, 9, 0)

    with pytest.raises(ValueError, match="Plano de saúde não aprovado"):
        sistema.agendarConsulta(
            paciente, medico, horario, "Plano de saúde", plano
        )

    assert sistema.listarConsultas() == []
    assert medico.agenda.verificarDisponibilidade(horario) is True

def test_agendarParticularAposRecusa(sistema, medico, monkeypatch, capsys):
    from main import agendarConsulta

    entradas = iter([
        "Ana Teste",
        "12345678909",
        "83900000000",
        "ana@example.com",
        "Cardiologia",
        "1",
        "10/12/2030 09:00",
        "2",
        "2",
        "s"
    ])

    monkeypatch.setattr("builtins.input", lambda mensagem: next(entradas))

    agendarConsulta(sistema)

    saida = capsys.readouterr().out
    consultas = sistema.listarConsultas()

    assert "Plano de saúde não aprovado" in saida
    assert len(consultas) == 1
    assert consultas[0].tipoAtendimento == "Particular"
    assert consultas[0].plano is None
    assert consultas[0].status == "Agendada"
    assert consultas[0].horario in medico.agenda.horariosReservados

def test_consultarHorariosPorEspecialidade(sistema, paciente, medico):
    horario = datetime(2030, 12, 10, 9, 0)

    outroMedico = Medico(
        2, "Mariana Teste", "67890",
        "Dermatologia", Agenda([horario])
    )

    sistema.medicos.append(outroMedico)

    sistema.agendarConsulta(
        paciente, medico, horario, "Particular"
    )

    medicos = sistema.buscarMedicos("Cardiologia")

    assert medicos == [medico]
    assert medicos[0].consultarDisponibilidade() == [
        datetime(2030, 12, 10, 10, 0)
    ]

def test_cancelarConsulta(sistema, paciente, medico):
    horario = datetime(2030, 12, 10, 9, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horario, "Particular"
    )

    assert sistema.cancelarConsulta(consulta.id) is True
    assert consulta.status == "Cancelada"
    assert medico.agenda.verificarDisponibilidade(horario) is True
    assert horario not in medico.agenda.horariosReservados
    assert consulta in sistema.listarConsultas()

def test_cancelarConsultaJaCancelada(sistema, paciente, medico):
    horario = datetime(2030, 12, 10, 9, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horario, "Particular"
    )

    sistema.cancelarConsulta(consulta.id)
    horariosOriginais = medico.consultarDisponibilidade()

    assert sistema.cancelarConsulta(consulta.id) is False
    assert consulta.status == "Cancelada"
    assert medico.consultarDisponibilidade() == horariosOriginais

def test_cancelarConsultaConcluida(sistema, paciente, medico):
    horario = datetime(2030, 12, 10, 9, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horario, "Particular"
    )

    consulta.concluir()
    horariosOriginais = medico.consultarDisponibilidade()

    assert sistema.cancelarConsulta(consulta.id) is False
    assert consulta.status == "Concluída"
    assert medico.consultarDisponibilidade() == horariosOriginais
    assert horario in medico.agenda.horariosReservados

def test_cancelarConsultaInexistente(sistema, medico):
    horariosOriginais = medico.consultarDisponibilidade()

    assert sistema.cancelarConsulta(999) is False
    assert sistema.listarConsultas() == []
    assert medico.consultarDisponibilidade() == horariosOriginais
    assert medico.agenda.horariosReservados == []

def test_cancelarConsultaInexistente(sistema, medico):
    horariosOriginais = medico.consultarDisponibilidade()

    assert sistema.cancelarConsulta(999) is False
    assert sistema.listarConsultas() == []
    assert medico.consultarDisponibilidade() == horariosOriginais
    assert medico.agenda.horariosReservados == []

def test_reagendarConsulta(sistema, paciente, medico):
    horarioOriginal = datetime(2030, 12, 10, 9, 0)
    novoHorario = datetime(2030, 12, 10, 10, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horarioOriginal, "Particular"
    )

    assert sistema.reagendarConsulta(consulta.id, novoHorario) is True
    assert consulta.horario == novoHorario
    assert consulta.status == "Agendada"
    assert medico.agenda.verificarDisponibilidade(horarioOriginal) is True
    assert medico.agenda.verificarDisponibilidade(novoHorario) is False
    assert medico.agenda.horariosReservados == [novoHorario]

def test_reagendarHorarioReservado(sistema, paciente, medico):
    horarioOriginal = datetime(2030, 12, 10, 9, 0)
    novoHorario = datetime(2030, 12, 10, 10, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horarioOriginal, "Particular"
    )

    outroPaciente = Paciente(
        2, "Maria Teste", "98765432100",
        "83912345678", "maria@example.com"
    )

    outraConsulta = sistema.agendarConsulta(
        outroPaciente, medico, novoHorario, "Particular"
    )

    assert sistema.reagendarConsulta(consulta.id, novoHorario) is False
    assert consulta.horario == horarioOriginal
    assert consulta.status == "Agendada"
    assert outraConsulta.horario == novoHorario
    assert medico.agenda.horariosReservados == [
        horarioOriginal, novoHorario
    ]

def test_reagendarConsultaCancelada(sistema, paciente, medico):
    horarioOriginal = datetime(2030, 12, 10, 9, 0)
    novoHorario = datetime(2030, 12, 10, 10, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horarioOriginal, "Particular"
    )

    sistema.cancelarConsulta(consulta.id)
    horariosOriginais = medico.consultarDisponibilidade()

    assert sistema.reagendarConsulta(consulta.id, novoHorario) is False
    assert consulta.status == "Cancelada"
    assert consulta.horario == horarioOriginal
    assert medico.consultarDisponibilidade() == horariosOriginais

def test_reagendarConsultaConcluida(sistema, paciente, medico):
    horarioOriginal = datetime(2030, 12, 10, 9, 0)
    novoHorario = datetime(2030, 12, 10, 10, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horarioOriginal, "Particular"
    )

    consulta.concluir()
    horariosOriginais = medico.consultarDisponibilidade()

    assert sistema.reagendarConsulta(consulta.id, novoHorario) is False
    assert consulta.status == "Concluída"
    assert consulta.horario == horarioOriginal
    assert medico.consultarDisponibilidade() == horariosOriginais

def test_reagendarConsultaInexistente(sistema, medico):
    novoHorario = datetime(2030, 12, 10, 10, 0)
    horariosOriginais = medico.consultarDisponibilidade()

    assert sistema.reagendarConsulta(999, novoHorario) is False
    assert sistema.listarConsultas() == []
    assert medico.consultarDisponibilidade() == horariosOriginais
    assert medico.agenda.horariosReservados == []

def test_reagendarPlanoInvalido(sistema, paciente, medico, plano):
    horarioOriginal = datetime(2030, 12, 10, 9, 0)
    novoHorario = datetime(2030, 12, 10, 10, 0)

    consulta = sistema.agendarConsulta(
        paciente, medico, horarioOriginal,
        "Plano de saúde", plano
    )

    plano.ativo = False

    assert sistema.reagendarConsulta(consulta.id, novoHorario) is False
    assert consulta.horario == horarioOriginal
    assert consulta.status == "Agendada"
    assert medico.agenda.verificarDisponibilidade(horarioOriginal) is False
    assert medico.agenda.verificarDisponibilidade(novoHorario) is True