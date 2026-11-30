#include "compras.h"
#include <stdio.h>

static void descartar_resto_linha(void)
{
	int caractere;
	while ((caractere = getchar()) != '\n' && caractere != EOF) {
	}
}

int main(void)
{
	int opcao;
	int dias_trabalhados = 0;
    int receita_total = 0;

	while (1) {
		printf("\n========================================\n"
			   "       MERCADO - SIMULADOR DE CAIXA\n"
			   "========================================\n"
			   "              DIA %02i\n"
			   "----------------------------------------\n"
			   "[1] Iniciar atendimento\n"
			   "[2] Encerrar\n"
			   "> ", dias_trabalhados + 1);

		if (scanf("%d", &opcao) != 1) {
			if (feof(stdin)) {
				break;
			}
			printf("Entrada invalida. Digite 1 ou 2.\n");
			descartar_resto_linha();
			continue;
		}
		descartar_resto_linha();

		if (opcao == 1) {
			Fila *fila = criar_fila();
			simular_dia(fila);
            receita_total += fila->receita;
			liberar_fila(fila);
			dias_trabalhados++;
		} else if (opcao == 2) {
			break;
		} else {
			printf("Opcao invalida. Digite 1 ou 2.\n");
		}
	}

	printf("\n========================================\n"
		   "           FIM DO EXPEDIENTE\n"
		   "========================================\n"
		   "Dias trabalhados: %d\n"
           "Receita gerada:  %d$\n"
		   "Obrigado por usar o simulador!\n", dias_trabalhados, receita_total);
	return 0;
}

