# Sistema de Agendamento de Consultas Médicas

Projeto desenvolvido para a disciplina de Teste de Software do curso de Engenharia de Computação do IFPB – Campus Campina Grande.

## Sobre o projeto

O sistema permite gerenciar agendamentos de consultas médicas, com foco na aplicação de técnicas de testes de software.

## Funcionalidades

- Agendamento de consultas;
- Cancelamento de consultas;
- Reagendamento de consultas;
- Consulta de horários disponíveis;
- Listagem de consultas;
- Validação de planos de saúde.

## Tecnologias utilizadas

- Python 3.12
- Pytest
- Git e GitHub

## Como executar

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Execute o sistema:

```bash
python main.py
```

## Como executar os testes

Testes unitários:

```bash
python -m pytest testes/test_unitarios.py -v
```

Testes de integração:

```bash
python -m pytest testes/test_integracao.py -v
```

Todos os testes:

```bash
python -m pytest -v
```

## Resultados dos testes

| Tipo de teste | Executados | Aprovados |
|---|---:|---:|
| Unitários | 29 | 29 |
| Integração | 18 | 18 |
| Total | 47 | 47 |

As evidências de execução estão disponíveis na pasta `evidencias`.

## Observações

O sistema utiliza dados fictícios, armazenamento em memória e simulação da validação de planos de saúde. Seu objetivo é acadêmico.

## Documentação do projeto

- [Relatório final do projeto (PDF)](docs/relatorio-final.pdf)
- [Diagrama de classes (PNG)](docs/diagrama-classes.png)
- [Diagrama de classes editável (Draw.io)](docs/diagrama-classes.drawio)

## Autoras

Projeto desenvolvido por:

- Maria Clara Colaço da Costa ([@claracolaco](https://github.com/claracolaco))
- Sophia Sales Fernandes ([@sophiasalesf](https://github.com/sophiasalesf))

Trabalho desenvolvido para a disciplina de Teste de Software,
do curso de Engenharia de Computação do IFPB — Campus Campina Grande,
ministrada pelo professor Breno Romero Mendes de Araujo,
no semestre 2026.2.