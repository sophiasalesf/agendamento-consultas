from datetime import datetime

class Agenda:
    def __init__(self, horariosDisponiveis: list[datetime]):
        self.horariosDisponiveis = horariosDisponiveis.copy()
        self.horariosReservados = []

    def verificarDisponibilidade(self, horario: datetime) -> bool:
        return horario in self.horariosDisponiveis

    def reservarHorario(self, horario: datetime) -> bool:
        if not self.verificarDisponibilidade(horario):
            return False

        self.horariosDisponiveis.remove(horario)
        self.horariosReservados.append(horario)
        return True

    def liberarHorario(self, horario: datetime) -> bool:
        if horario not in self.horariosReservados:
            return False

        self.horariosReservados.remove(horario)
        self.horariosDisponiveis.append(horario)
        return True

    def listarDisponiveis(self) -> list[datetime]:
        return sorted(self.horariosDisponiveis)