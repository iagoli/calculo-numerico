"""
Menu principal do Projeto de Cálculo Numérico.

Primeiro nível: escolher qual programa rodar.
Segundo nível: o menu próprio de cada programa (em programas/).

Dentro de qualquer programa:
  - a opção 0 volta para este menu;
  - Ctrl+C também volta para este menu (sem fechar tudo);
  - um erro inesperado é exibido e você volta para este menu.
"""
import importlib
import traceback

# (rótulo exibido, módulo em programas/, função que abre o menu do programa)
PROGRAMAS = [
    ("Calculadora de Binários (conversão decimal <-> binário)", "Calculadora_de_binarios", "main"),
    ("Sistemas Lineares (Gauss e Decomposição LU)",             "Decomposicao",            "main"),
    ("Interpolação Polinomial (Lagrange, Newton, Gregory-Newton, erro)", "Interpolacao",  "menu"),
    ("Ajuste de Curvas (Regressão linear/polinomial, gráficos)", "Ajustes_de_curvas",      "menu"),
    ("Integração Numérica (Trapézio, Simpson 1/3 e 3/8)",       "Integracao_numerica",     "menu"),
    ("Equações Diferenciais (Euler, RK2, RK4, sistemas)", "Equacoes_diferenciais", "menu"),
    ("Raízes de Funções (Bisseção, Newton, Secante)",           "Raizes_de_funcoes",       "menu"),
]


def executar_programa(rotulo, modulo_nome, funcao_nome):
    print(f"\n>>> Abrindo: {rotulo}")
    try:
        # Importa só quando é escolhido: se faltar uma biblioteca (ex.: matplotlib)
        # apenas esse programa fica indisponível, os demais continuam funcionando.
        modulo = importlib.import_module(f"programas.{modulo_nome}")
        getattr(modulo, funcao_nome)()
    except KeyboardInterrupt:
        print("\n\n(Ctrl+C) Programa interrompido.")
    except ModuleNotFoundError as e:
        print(f"\nNão foi possível abrir o programa: falta a biblioteca '{e.name}'.")
        print("Instale com:  pip install -r requirements.txt")
    except Exception:
        print("\nOcorreu um erro inesperado neste programa:")
        traceback.print_exc()
    print("<<< Retornando ao menu principal.")


def exibir_menu_principal():
    while True:
        print("\n=================================================")
        print("        PROJETO DE CÁLCULO NUMÉRICO")
        print("=================================================")
        for i, (rotulo, _, _) in enumerate(PROGRAMAS, start=1):
            print(f"{i}. {rotulo}")
        print("0. Sair")

        try:
            escolha = input("\nEscolha o programa: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nEncerrando. Até mais!")
            break

        if escolha == "0":
            print("Encerrando. Até mais!")
            break
        if escolha.isdigit() and 1 <= int(escolha) <= len(PROGRAMAS):
            executar_programa(*PROGRAMAS[int(escolha) - 1])
        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    exibir_menu_principal()
