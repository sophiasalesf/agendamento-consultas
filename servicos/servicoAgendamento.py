from datetime import datetime
from modelos.paciente import Paciente
from modelos.medico import Medico
from modelos.consulta import Consulta
from modelos.planoSaude import PlanoSaude
from servicos.servicoPlanoSaude import ServicoPlanoSaude

class ServicoAgendamento:
    def __init__(self, medicos: list[Medico],
                 servicoPlanoSaude: ServicoPlanoSaude):
        self.consultas = []
        self.medicos = medicos.copy()
        self.servicoPlanoSaude = servicoPlanoSaude

    def agendarConsulta(self, paciente: Paciente, medico: Medico, horario: datetime, tipoAtendimento: str, plano: PlanoSaude | None = None) -> Consulta:

        if not paciente.validarDados():
            raise ValueError("Dados do paciente inválidos.")

        if medico not in self.medicos:
            raise ValueError("Médico não encontrado.")

        if not medico.agenda.verificarDisponibilidade(horario):
            raise ValueError("Horário indisponível.")

        if tipoAtendimento == "Plano de saúde":
            if plano is None:
                raise ValueError("Plano de saúde não informado.")

            if not self.servicoPlanoSaude.validarPlano(
                    plano, medico.especialidade):
                raise ValueError("Plano de saúde não aprovado.")

        elif tipoAtendimento == "Particular":
            plano = None

        else:
            raise ValueError("Tipo de atendimento inválido.")

        medico.agenda.reservarHorario(horario)

        consulta = Consulta(
            len(self.consultas) + 1,
            paciente,
            medico,
            horario,
            tipoAtendimento,
            plano
        )

        self.consultas.append(consulta)
        return consulta

    def cancelarConsulta(self, idConsulta: int) -> bool:
        consulta = self.buscarConsulta(idConsulta)

        if consulta is None or not consulta.estaAtiva():
            return False

        if not consulta.medico.agenda.liberarHorario(consulta.horario):
            return False

        return consulta.cancelar()

    def reagendarConsulta(self, idConsulta: int,
                          novoHorario: datetime) -> bool:

        consulta = self.buscarConsulta(idConsulta)

        if consulta is None or not consulta.estaAtiva():
            return False

        agenda = consulta.medico.agenda

        if not agenda.verificarDisponibilidade(novoHorario):
            return False

        if consulta.tipoAtendimento == "Plano de saúde":
            if consulta.plano is None:
                return False

            if not self.servicoPlanoSaude.validarPlano(
                    consulta.plano, consulta.medico.especialidade):
                return False

        if not agenda.reservarHorario(novoHorario):
            return False

        if not agenda.liberarHorario(consulta.horario):
            agenda.liberarHorario(novoHorario)
            return False

        return consulta.reagendar(novoHorario)

    def buscarConsulta(self, idConsulta: int) -> Consulta | None:
        for consulta in self.consultas:
            if consulta.id == idConsulta:
                return consulta

        return None

    def listarConsultas(self) -> list[Consulta]:
        return self.consultas.copy()

    def buscarMedicos(self, especialidade: str) -> list[Medico]:
        return [
            medico for medico in self.medicos
            if medico.especialidade.lower() == especialidade.lower()
        ]