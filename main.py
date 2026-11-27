from datetime import datetime

from modelos.paciente import Paciente
from modelos.agenda import Agenda
from modelos.medico import Medico
from modelos.planoSaude import PlanoSaude
from servicos.servicoPlanoSaude import ServicoPlanoSaude
from servicos.servicoAgendamento import ServicoAgendamento

def criarSistema():
    horarios = [
        datetime(2030, 12, 10, 9, 0),
        datetime(2030, 12, 10, 10, 0)
    ]

    medicos = [
        Medico(1, "Carlos Teste", "12345", "Cardiologia", Agenda(horarios)),
        Medico(2, "Mariana Teste", "67890", "Dermatologia", Agenda(horarios))
    ]

    return ServicoAgendamento(medicos, ServicoPlanoSaude())

def lerHorario():
    horario = input("Data e horário (dd/mm/aaaa hh:mm): ").strip()
    return datetime.strptime(horario, "%d/%m/%Y %H:%M")

def escolherPlano():
    planos = {
        "1": PlanoSaude("001", "Plano Teste", True,
                        ["Cardiologia"], True),
        "2": PlanoSaude("002", "Plano Teste", False,
                        ["Cardiologia"], True),
        "3": PlanoSaude("003", "Plano Teste", True,
                        ["Dermatologia"], True),
        "4": PlanoSaude("004", "Plano Teste", True,
                        ["Cardiologia"], False)
    }

    print("\nPlanos disponíveis para simulação:")
    print("1 - Plano ativo e válido")
    print("2 - Plano inativo")
    print("3 - Plano com cobertura para Dermatologia")
    print("4 - Plano com paciente não elegível")

    opcao = input("Escolha o plano: ")

    if opcao not in planos:
        raise ValueError("Opção de plano inválida.")

    return planos[opcao]

def consultarDisponibilidade(sistema):
    especialidade = input("Especialidade: ")
    medicos = sistema.buscarMedicos(especialidade)

    if not medicos:
        print("Nenhum médico encontrado.")
        return medicos

    for medico in medicos:
        print(f"\n{medico.id} - {medico.nome}")

        horarios = medico.consultarDisponibilidade()

        if not horarios:
            print("Nenhum horário disponível.")

        for horario in horarios:
            print(horario.strftime("%d/%m/%Y %H:%M"))

    return medicos

def agendarConsulta(sistema):
    print("\nAgendamento de consulta")

    paciente = Paciente(
        len(sistema.consultas) + 1,
        input("Nome: "),
        input("CPF: "),
        input("Telefone: "),
        input("E-mail: ")
    )

    medicos = consultarDisponibilidade(sistema)

    if not medicos:
        return

    idMedico = int(input("Identificador do médico: "))

    medicoSelecionado = None

    for medico in medicos:
        if medico.id == idMedico:
            medicoSelecionado = medico
            break

    if medicoSelecionado is None:
        print("Médico não encontrado.")
        return

    horario = lerHorario()

    print("\n1 - Particular")
    print("2 - Plano de saúde")

    opcao = input("Tipo de atendimento: ")
    plano = None

    if opcao == "1":
        tipoAtendimento = "Particular"
    elif opcao == "2":
        tipoAtendimento = "Plano de saúde"
        plano = escolherPlano()
    else:
        print("Opção inválida.")
        return

    try:
        consulta = sistema.agendarConsulta(paciente, medicoSelecionado, horario, tipoAtendimento, plano)

    except ValueError as erro:
        print(erro)

        if str(erro) != "Plano de saúde não aprovado.":
            return

        opcao = input("Deseja atendimento particular? (s/n): ")

        if opcao.lower() != "s":
            return

        consulta = sistema.agendarConsulta(
            paciente, medicoSelecionado, horario, "Particular"
        )

    print(f"Consulta {consulta.id} agendada com sucesso!")

def buscarConsultaAtiva(sistema):
    idConsulta = int(input("Identificador da consulta: "))
    consulta = sistema.buscarConsulta(idConsulta)

    if consulta is None:
        print("Consulta não encontrada.")
        return None

    if not consulta.estaAtiva():
        print(f"A consulta está com status {consulta.status}.")
        return None

    return consulta

def cancelarConsulta(sistema):
    print("\nCancelamento de consulta")

    consulta = buscarConsultaAtiva(sistema)

    if consulta is None:
        return

    if sistema.cancelarConsulta(consulta.id):
        print("Consulta cancelada com sucesso!")
    else:
        print("Não foi possível cancelar a consulta.")

def reagendarConsulta(sistema):
    print("\nReagendamento de consulta")

    consulta = buscarConsultaAtiva(sistema)

    if consulta is None:
        return

    print("\nHorários disponíveis:")

    for horario in consulta.medico.consultarDisponibilidade():
        print(horario.strftime("%d/%m/%Y %H:%M"))

    novoHorario = lerHorario()

    if sistema.reagendarConsulta(consulta.id, novoHorario):
        print("Consulta reagendada com sucesso!")

    elif not consulta.medico.agenda.verificarDisponibilidade(novoHorario):
        print("Novo horário indisponível.")

    else:
        print("Não foi possível reagendar a consulta. "
              "Verifique as condições do agendamento e do plano.")

def listarConsultas(sistema):
    consultas = sistema.listarConsultas()

    if not consultas:
        print("Nenhuma consulta registrada.")
        return

    for consulta in consultas:
        print(f"\nConsulta: {consulta.id}")
        print(f"Paciente: {consulta.paciente.nome}")
        print(f"Médico: {consulta.medico.nome}")
        print(f"Especialidade: {consulta.medico.especialidade}")
        print(f"Horário: {consulta.horario.strftime('%d/%m/%Y %H:%M')}")
        print(f"Atendimento: {consulta.tipoAtendimento}")
        print(f"Status: {consulta.status}")

def validarPlano(sistema):
    print("\nValidação de plano de saúde")

    plano = escolherPlano()
    especialidade = input("Especialidade: ")

    if sistema.servicoPlanoSaude.validarPlano(plano, especialidade):
        print("Plano de saúde aprovado.")
    else:
        print("Plano de saúde não aprovado.")

def concluirConsulta(sistema):
    print("\nConclusão de consulta")

    consulta = buscarConsultaAtiva(sistema)

    if consulta is None:
        return

    if consulta.concluir():
        print("Consulta concluída com sucesso!")


def menu():
    sistema = criarSistema()

    while True:
        print("\nSistema de Agendamento de Consultas Médicas")
        print("1 - Agendar consulta")
        print("2 - Cancelar consulta")
        print("3 - Reagendar consulta")
        print("4 - Consultar disponibilidade")
        print("5 - Listar consultas")
        print("6 - Validar plano de saúde")
        print("7 - Concluir consulta")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ")

        try:
            if opcao == "1":
                agendarConsulta(sistema)
            elif opcao == "2":
                cancelarConsulta(sistema)
            elif opcao == "3":
                reagendarConsulta(sistema)
            elif opcao == "4":
                consultarDisponibilidade(sistema)
            elif opcao == "5":
                listarConsultas(sistema)
            elif opcao == "6":
                validarPlano(sistema)
            elif opcao == "7":
                concluirConsulta(sistema)
            elif opcao == "0":
                print("Sistema encerrado.")
                break
            else:
                print("Opção inválida.")

        except ValueError as erro:
            print(f"Entrada inválida: {erro}")

if __name__ == "__main__":
    menu()    