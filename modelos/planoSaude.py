class PlanoSaude:
    def __init__(self, numeroCarteirinha: str, operadora: str, ativo: bool, especialidadesCobertas: list[str], pacienteElegivel: bool):
        self.numeroCarteirinha = numeroCarteirinha
        self.operadora = operadora
        self.ativo = ativo
        self.especialidadesCobertas = especialidadesCobertas.copy()
        self.pacienteElegivel = pacienteElegivel

    def estaAtivo(self) -> bool:
        return self.ativo

    def possuiCobertura(self, especialidade: str) -> bool:
        return especialidade in self.especialidadesCobertas

    def pacienteEstaElegivel(self) -> bool:
        return self.pacienteElegivel