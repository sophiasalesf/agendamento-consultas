from datetime import datetime
from modelos.paciente import Paciente
from modelos.medico import Medico
from modelos.planoSaude import PlanoSaude

class Consulta:
    def __init__(self, id: int, paciente: Paciente, medico: Medico, horario: datetime, tipoAtendimento: str, plano: PlanoSaude | None = None):
        self.id = id
        self.paciente = paciente
        self.medico = medico
        self.horario = horario
        self.tipoAtendimento = tipoAtendimento
        self.plano = plano
        self.status = "Agendada"

    def cancelar(self) -> bool:
        if not self.estaAtiva():
            return False

        self.status = "Cancelada"
        return True

    def reagendar(self, novoHorario: datetime) -> bool:
        if not self.estaAtiva():
            return False

        self.horario = novoHorario
        return True

    def concluir(self) -> bool:
        if not self.estaAtiva():
            return False

        self.status = "Concluída"
        return True

    def estaAtiva(self) -> bool:
        return self.status == "Agendada"