class Paciente:
    def __init__(self, id: int, nome: str, cpf: str, telefone: str, email: str):
        self.id = id
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.email = email

    def validarDados(self) -> bool:
        if not self.nome.strip():
            return False

        if len(self.cpf) != 11 or not self.cpf.isdigit():
            return False

        if not self.telefone.strip():
            return False

        if "@" not in self.email:
            return False

        return True