from flask import Flask, jsonify, render_template
import ctypes
import os
import random
import threading

app = Flask(__name__)
app.config["turnos_trabalhados"] = 0
app.config["expediente_encerrado"] = False
app.config["receita_total"] = 0
app.config["ultimo_resultado"] = None
estado_lock = threading.Lock()

_base_dir = os.path.dirname(os.path.abspath(__file__))
_lib_path = os.path.join(_base_dir, "libcompras.so")
if not os.path.isfile(_lib_path):
	raise RuntimeError(
		"Biblioteca C nao encontrada. Compile com: "
		"gcc -shared -fPIC -O2 compras.c -o libcompras.so"
	)
lib = ctypes.CDLL(_lib_path)
libc = ctypes.CDLL(None)
libc.free.argtypes = [ctypes.c_void_p]
libc.free.restype = None

class Carrinho(ctypes.Structure):
	_fields_ = [
		("banana", ctypes.c_int),
		("feijao", ctypes.c_int),
		("leite", ctypes.c_int),
		("arroz", ctypes.c_int),
		("valor", ctypes.c_int),
	]

class Cliente(ctypes.Structure):
	_fields_ = [
		("id", ctypes.c_int),
		("nota", ctypes.c_int * 5),
		("carrinho", Carrinho),
	]

class Elemento(ctypes.Structure):
	pass

ElementoPtr = ctypes.POINTER(Elemento)
Elemento._fields_ = [
	("cliente", Cliente),
	("prox", ElementoPtr),
]

class Fila(ctypes.Structure):
	_fields_ = [
		("inicio", ElementoPtr),
		("fim", ElementoPtr),
		("receita", ctypes.c_int),
	]

FilaPtr = ctypes.POINTER(Fila)
ClientePtr = ctypes.POINTER(Cliente)

lib.somar_carrinho.restype = None
lib.somar_carrinho.argtypes = [ClientePtr]

lib.gerar_dinheiro.restype = None
lib.gerar_dinheiro.argtypes = [ClientePtr]

lib.pagar_conta.restype = ctypes.c_int
lib.pagar_conta.argtypes = [ClientePtr, FilaPtr]

lib.criar_fila.restype = FilaPtr
lib.criar_fila.argtypes = []

lib.inserir_na_fila.restype = ctypes.c_int
lib.inserir_na_fila.argtypes = [FilaPtr, Cliente]

lib.atender.restype = ElementoPtr
lib.atender.argtypes = [FilaPtr]

lib.liberar_fila.restype = None
lib.liberar_fila.argtypes = [FilaPtr]


def _simular_dia():
	fila = lib.criar_fila()
	if not fila:
		raise MemoryError("Não foi possível criar a fila de atendimento.")

	try:
		for indice in range(10):
			cliente = Cliente()
			cliente.id = indice + 1
			cliente.carrinho.arroz = random.randint(1, 18)
			cliente.carrinho.banana = random.randint(1, 15)
			cliente.carrinho.feijao = random.randint(1, 15)
			cliente.carrinho.leite = random.randint(1, 12)

			if not lib.inserir_na_fila(fila, cliente):
				raise MemoryError("Não foi possível adicionar um cliente à fila.")

		clientes = []
		while True:
			elemento = lib.atender(fila)
			if not elemento:
				break

			try:
				cliente = elemento.contents.cliente
				cliente_ptr = ctypes.byref(cliente)
				lib.somar_carrinho(cliente_ptr)
				lib.gerar_dinheiro(cliente_ptr)
				pagamento_aprovado = bool(lib.pagar_conta(cliente_ptr, fila))
				dinheiro = sum(cliente.nota)

				clientes.append({
					"id": cliente.id,
					"carrinho": {
						"banana": cliente.carrinho.banana,
						"feijao": cliente.carrinho.feijao,
						"leite": cliente.carrinho.leite,
						"arroz": cliente.carrinho.arroz,
					},
					"total": cliente.carrinho.valor,
					"dinheiro": dinheiro,
					"pagamento_aprovado": pagamento_aprovado,
				})
			finally:
				libc.free(ctypes.cast(elemento, ctypes.c_void_p))

		return clientes, int(fila.contents.receita)
	finally:
		lib.liberar_fila(fila)


@app.get("/")
def index():
	with estado_lock:
		estado = {
			"turnos_trabalhados": app.config["turnos_trabalhados"],
			"receita_total": app.config["receita_total"],
			"expediente_encerrado": app.config["expediente_encerrado"],
			"ultimo_resultado": app.config["ultimo_resultado"],
		}
	return render_template("index.html", estado=estado)


@app.post("/api/simular")
def api_simular():
	with estado_lock:
		if app.config["expediente_encerrado"]:
			return jsonify({"erro": "O expediente já foi encerrado."}), 409

	try:
		clientes, receita_dia = _simular_dia()
	except MemoryError as erro:
		return jsonify({"erro": str(erro)}), 503
	except Exception:
		app.logger.exception("Falha ao executar a simulação")
		return jsonify({"erro": "Não foi possível concluir a simulação."}), 500

	with estado_lock:
		app.config["turnos_trabalhados"] += 1
		app.config["receita_total"] += receita_dia
	aprovados = [cliente for cliente in clientes if cliente["pagamento_aprovado"]]
	resultado = {
		"clientes": clientes,
		"turnos_trabalhados": app.config["turnos_trabalhados"],
		"receita_total": app.config["receita_total"],
		"resumo": {
			"atendidos": len(clientes),
			"aprovados": len(aprovados),
			"recusados": len(clientes) - len(aprovados),
			"total_vendido": receita_dia,
		},
	}
	with estado_lock:
		app.config["ultimo_resultado"] = resultado
	return jsonify(resultado)


@app.post("/api/encerrar")
def api_encerrar():
	with estado_lock:
		app.config["expediente_encerrado"] = True
	return jsonify({
		"encerrado": True,
		"turnos_trabalhados": app.config["turnos_trabalhados"],
	})


@app.post("/api/reiniciar")
def api_reiniciar():
	with estado_lock:
		app.config["turnos_trabalhados"] = 0
		app.config["expediente_encerrado"] = False
		app.config["receita_total"] = 0
		app.config["ultimo_resultado"] = None
	return jsonify({"reiniciado": True})


if __name__ == "__main__":
	app.run(host="127.0.0.1", port=5000, debug=True)


