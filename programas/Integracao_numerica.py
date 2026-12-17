import math

# -------------------------------------------------------------------
# REGRAS COMPOSTAS
# -------------------------------------------------------------------
# Cada regra: (nome, coeficiente de h, pesos internos que se repetem).
# O tamanho do ciclo de pesos é também o múltiplo exigido para n;
# n igual a esse tamanho corresponde à regra simples.
REGRAS = {
    '1': ("Regra do Trapézio", 1 / 2, (2,)),
    '2': ("Regra de 1/3 de Simpson", 1 / 3, (4, 2)),
    '3': ("Regra de 3/8 de Simpson", 3 / 8, (3, 3, 2)),
}

FUNCOES = {nome: valor for nome, valor in vars(math).items() if not nome.startswith("_")}
FUNCOES.update(abs=abs, ln=math.log, sen=math.sin, tg=math.tan)


def validar_subintervalos(n, multiplo):
    if n < 1 or n % multiplo != 0:
        raise ValueError(f"a regra exige n múltiplo de {multiplo} (n >= {multiplo}), mas n = {n}.")


def gerar_pesos(n, internos):
    return [1] + [internos[(i - 1) % len(internos)] for i in range(1, n)] + [1]


def integrar(y, h, coeficiente, pesos):
    """Calcula I = coeficiente * h * Σ(peso_i * y_i)."""
    soma = 0.0
    for peso, yi in zip(pesos, y):
        soma += peso * yi
    return coeficiente * h * soma


# -------------------------------------------------------------------
# FUNÇÕES DE OBTENÇÃO DE DADOS
# -------------------------------------------------------------------
def avaliar(expressao, **variaveis):
    """Avalia uma expressão numérica; levanta ValueError se for inválida."""
    try:
        valor = float(eval(expressao.strip().replace("^", "**"),
                           {"__builtins__": {}}, {**FUNCOES, **variaveis}))
    except (ValueError, ArithmeticError, NameError, SyntaxError, TypeError) as e:
        local = f" em x = {variaveis['x']}" if variaveis else ""
        raise ValueError(f"não foi possível avaliar '{expressao}'{local} ({e}).") from e
    if not math.isfinite(valor):
        raise ValueError(f"'{expressao}' não resulta em um número finito.")
    return valor


def obter_por_funcao(multiplo):
    f = input("Digite a função f(x) (ex: 'x**2 * exp(-x)'): ")
    a = avaliar(input("Digite o limite inferior a: "))
    b = avaliar(input("Digite o limite superior b: "))
    n = avaliar(input(f"Digite o número de subintervalos n (múltiplo de {multiplo}): "))
    if n != int(n):
        raise ValueError("n deve ser um número inteiro.")
    n = int(n)
    validar_subintervalos(n, multiplo)

    h = (b - a) / n
    x = [a + i * h for i in range(n)] + [b]
    return x, [avaliar(f, x=xi) for xi in x], h


def obter_por_tabela(multiplo):
    x = [avaliar(v) for v in input("Digite os valores de x separados por espaço: ").split()]
    y = [avaliar(v) for v in input("Digite os valores de y separados por espaço: ").split()]
    if len(x) != len(y):
        raise ValueError("as listas de x e y devem ter o mesmo número de pontos.")
    n = len(x) - 1
    validar_subintervalos(n, multiplo)

    h = (x[-1] - x[0]) / n
    if h == 0 or any(abs(x[i + 1] - x[i] - h) > 1e-6 * abs(h) for i in range(n)):
        raise ValueError("os pontos x devem ser distintos e igualmente espaçados.")
    return x, y, h


ENTRADAS = {'1': obter_por_funcao, '2': obter_por_tabela}


# -------------------------------------------------------------------
# EXIBIÇÃO
# -------------------------------------------------------------------
def exibir_resultado(nome, multiplo, x, y, h, pesos, resultado):
    n = len(x) - 1
    tipo = "simples" if n == multiplo else "composta"
    print("\n--- Resultado ---")
    print(f"Método Utilizado: {nome} ({tipo})")
    print(f"Intervalo: [{x[0]:g}, {x[-1]:g}]   n = {n}   h = {h:.6g}")
    print(f"\n{'i':>4} {'x':>14} {'f(x)':>16} {'peso':>6}")
    for i, (xi, yi, peso) in enumerate(zip(x, y, pesos)):
        print(f"{i:>4} {xi:>14.6f} {yi:>16.6f} {peso:>6}")
    print(f"\nIntegral aproximada: I = {resultado:.6f}")
    print("-------------------")


# -------------------------------------------------------------------
# MENU
# -------------------------------------------------------------------
def menu():
    while True:
        print("\n--- Integração Numérica ---")
        for opcao, (nome, _, internos) in REGRAS.items():
            print(f"{opcao}. {nome} (n múltiplo de {len(internos)})")
        print("0. Voltar ao menu principal")

        escolha = input("Escolha uma opção: ").strip()

        if escolha == '0':
            print("Voltando ao menu principal...")
            break
        if escolha not in REGRAS:
            print("Opção inválida. Tente novamente.")
            continue

        entrada = input("\nDados: 1. Função f(x)  2. Tabela de pontos: ").strip()
        if entrada not in ENTRADAS:
            print("Opção inválida. Tente novamente.")
            continue

        nome, coeficiente, internos = REGRAS[escolha]
        multiplo = len(internos)
        try:
            x, y, h = ENTRADAS[entrada](multiplo)
            pesos = gerar_pesos(len(x) - 1, internos)
            resultado = integrar(y, h, coeficiente, pesos)
            exibir_resultado(nome, multiplo, x, y, h, pesos, resultado)
        except ValueError as e:
            print(f"\nErro: {e}")

        input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    menu()
