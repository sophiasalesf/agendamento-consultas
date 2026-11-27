from modelos.planoSaude import PlanoSaude

class ServicoPlanoSaude:
    def validarPlano(self, plano: PlanoSaude, especialidade: str) -> bool:
        return (
            plano.estaAtivo()
            and plano.possuiCobertura(especialidade)
            and plano.pacienteEstaElegivel()
        )