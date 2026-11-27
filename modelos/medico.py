from datetime import datetime
from modelos.agenda import Agenda

class Medico:
    def __init__(self, id: int, nome: str, crm: str,
                 especialidade: str, agenda: Agenda):
        self.id = id
        self.nome = nome
        self.crm = crm
        self.especialidade = especialidade
        self.agenda = agenda

    def consultarDisponibilidade(self) -> list[datetime]:
        return self.agenda.listarDisponiveis()