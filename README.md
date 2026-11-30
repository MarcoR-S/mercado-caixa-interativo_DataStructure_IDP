# 🛒 Mercado Caixa Interativo

<p align="center">
	Simulador de caixa de supermercado com interface web em Python e processamento de filas em C.
</p>

<p align="center">
	<img src="https://img.shields.io/badge/C-00599C?style=for-the-badge&logo=c&logoColor=white" alt="Linguagem C">
	<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
	<img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
</p>

Projeto desenvolvido para a Prova Prática de Estrutura de Dados do IDP, 2º semestre de 2026. A aplicação demonstra o funcionamento de uma fila FIFO de clientes, com a lógica de compras e atendimento implementada em C e uma interface amigável servida pelo Flask.

## ✨ Funcionalidades

- Simula o atendimento de 10 clientes por turno.
- Gera carrinhos com produtos e quantidades aleatórias.
- Calcula os totais e processa pagamentos usando as funções em C.
- Exibe clientes atendidos, pagamentos aprovados ou recusados e receita.
- Permite encerrar e reiniciar o expediente.

## 🧰 Tecnologias

- **C:** estruturas, ponteiros, fila FIFO e processamento dos pagamentos.
- **Python:** integração com a biblioteca C por meio de `ctypes`.
- **Flask:** servidor web e rotas da aplicação.
- **HTML, CSS e JavaScript:** interface do simulador.

## 🚀 Como executar

### Pré-requisitos

- Python 3
- GCC
- Navegador web

No Ubuntu ou Debian, instale o compilador C, se necessário:

```bash
sudo apt update
sudo apt install build-essential python3-venv
```

### Instalação e inicialização

Na pasta do projeto, compile a biblioteca C, crie um ambiente virtual e instale as dependências:

```bash
gcc -shared -fPIC -O2 compras.c -o libcompras.so
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000) no navegador. Para parar o servidor, pressione `Ctrl+C` no terminal.

> A biblioteca `libcompras.so` precisa ser recompilada sempre que o código C for alterado.

## 🗂️ Estrutura do projeto

```text
.
├── app.py              # Aplicação Flask e integração com C
├── compras.c           # Implementação das funções de compras e fila
├── compras.h           # Estruturas e declarações em C
├── requirements.txt    # Dependências Python
├── templates/
│   └── index.html      # Página do simulador
└── static/
		├── app.css         # Estilos da interface
		└── app.js          # Interações da página
```

## 🎓 Conceitos praticados

Filas FIFO, estruturas (`struct`), ponteiros, alocação e liberação de memória e integração entre C e Python.