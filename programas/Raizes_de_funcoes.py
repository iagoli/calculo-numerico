import math

FUNCOES = {nome: valor for nome, valor in vars(math).items() if not nome.startswith("_")}
FUNCOES.update(abs=abs, ln=math.log, sen=math.sin, tg=math.tan)

TOLERANCIA_PADRAO = 1e-6
MAX_ITERACOES_PADRAO = 100

BISSECAO = "Método da Bisseção"
NEWTON = "Método de Newton"
SECANTE = "Método da Secante"

# Colunas da tabela de cada método e posição, na linha, da nova aproximação de x.
TABELAS = {
    BISSECAO: (("a", "b", "x = (a+b)/2", "f(x)"), 3),
    NEWTON: (("x(k-1)", "f(x(k-1))", "f'(x(k-1))", "x(k)"), 4),
    SECANTE: (("x(k-1)", "x(k)", "x(k+1)", "f(x(k+1))"), 3),
}


# -------------------------------------------------------------------
# MÉTODOS
# -------------------------------------------------------------------
# Cada método devolve (raiz, convergiu, linhas da tabela de iterações).
# Critério de parada: erro < tolerância, ou f(x) exatamente igual a zero.
def bissecao(f, a, b, tolerancia, max_iteracoes):
    """
    Divide [a, b] ao meio e mantém a metade em que f troca de sinal.
    O erro (b - a)/2 é o limite da distância entre o ponto médio e a raiz.
    """
    if a >= b:
        raise ValueError("é preciso a < b.")
    fa, fb = f(a), f(b)
    if fa == 0:
        return a, True, []
    if fb == 0:
        return b, True, []
    if (fa > 0) == (fb > 0):
        raise ValueError(f"f(a) = {fa:.6g} e f(b) = {fb:.6g} têm o mesmo sinal; "
                         "o método exige f(a)·f(b) < 0.")

    linhas = []
    for k in range(1, max_iteracoes + 1):
        m = (a + b) / 2
        fm = f(m)
        erro = (b - a) / 2
        linhas.append((k, a, b, m, fm, erro))
        if fm == 0 or erro < tolerancia:
            return m, True, linhas
        if (fa > 0) != (fm > 0):
            b = m
        else:
            a, fa = m, fm
    return m, False, linhas


def newton(f, df, x, tolerancia, max_iteracoes):
    """x(k+1) = x(k) - f(x(k)) / f'(x(k))"""
    fx = f(x)
    if fx == 0:
        return x, True, []

    linhas = []
    for k in range(1, max_iteracoes + 1):
        dfx = df(x)
        if dfx == 0:
            raise ValueError(f"f'(x) = 0 em x = {x:.6g} (iteração {k}); tente outro x0.")
        x_novo = x - fx / dfx
        f_novo = f(x_novo)
        erro = abs(x_novo - x)
        linhas.append((k, x, fx, dfx, x_novo, erro))
        x, fx = x_novo, f_novo
        if fx == 0 or erro < tolerancia:
            return x, True, linhas
    return x, False, linhas


def secante(f, x0, x1, tolerancia, max_iteracoes):
    """x(k+1) = x(k) - f(x(k))·(x(k) - x(k-1)) / (f(x(k)) - f(x(k-1)))"""
    if x0 == x1:
        raise ValueError("x0 e x1 devem ser diferentes.")
    f0, f1 = f(x0), f(x1)
    if f0 == 0:
        return x0, True, []
    if f1 == 0:
        return x1, True, []

    linhas = []
    for k in range(1, max_iteracoes + 1):
        if f1 == f0:
            raise ValueError(f"f({x0:.6g}) = f({x1:.6g}) (iteração {k}): a secante é "
                             "horizontal; tente outros pontos iniciais.")
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        f2 = f(x2)
        erro = abs(x2 - x1)
        linhas.append((k, x0, x1, x2, f2, erro))
        x0, f0, x1, f1 = x1, f1, x2, f2
        if f1 == 0 or erro < tolerancia:
            return x1, True, linhas
    return x1, False, linhas


def derivada_numerica(f):
    """Aproxima f'(x) pela diferença central [f(x + h) - f(x - h)] / 2h."""
    def df(x):
        h = 1e-5 * max(1.0, abs(x))
        return (f(x + h) - f(x - h)) / (2 * h)
    return df


# -------------------------------------------------------------------
# ENTRADA DE DADOS
# -------------------------------------------------------------------
def criar_funcao(expressao):
    """Transforma o texto digitado em uma função de x."""
    texto = expressao.strip().replace("^", "**")
    if not texto:
        raise ValueError("expressão vazia.")
    try:
        codigo = compile(texto, "<expressão>", "eval")
    except SyntaxError as e:
        raise ValueError(f"expressão inválida '{texto}'.") from e

    def funcao(x=None):
        variaveis = {} if x is None else {"x": x}
        local = "" if x is None else f" em x = {x:.6g}"
        try:
            valor = float(eval(codigo, {"__builtins__": {}}, {**FUNCOES, **variaveis}))
        except (ValueError, ArithmeticError, NameError, TypeError) as e:
            raise ValueError(f"não foi possível avaliar '{texto}'{local} ({e}).") from e
        if not math.isfinite(valor):
            raise ValueError(f"'{texto}' não resulta em um número finito{local}.")
        return valor

    return funcao


def ler_numero(mensagem, padrao=None):
    texto = input(mensagem).strip()
    if not texto and padrao is not None:
        return padrao
    return criar_funcao(texto)()


def ler_funcao():
    return criar_funcao(input("Digite a função f(x) (ex: 'x**3 - 9*x + 3'): "))


def ler_parada():
    tolerancia = ler_numero(f"Tolerância (Enter = {TOLERANCIA_PADRAO:g}): ", TOLERANCIA_PADRAO)
    if tolerancia <= 0:
        raise ValueError("a tolerância deve ser maior que zero.")
    maximo = ler_numero(f"Máximo de iterações (Enter = {MAX_ITERACOES_PADRAO}): ",
                        MAX_ITERACOES_PADRAO)
    if maximo != int(maximo) or maximo < 1:
        raise ValueError("o máximo de iterações deve ser um inteiro maior que zero.")
    return tolerancia, int(maximo)


def ler_derivada(f):
    texto = input("Digite a derivada f'(x) (Enter = aproximar numericamente): ").strip()
    return criar_funcao(texto) if texto else derivada_numerica(f)


def ler_sim_nao(mensagem):
    return input(mensagem).strip().lower() in ("s", "sim")


# -------------------------------------------------------------------
# EXIBIÇÃO
# -------------------------------------------------------------------
def exibir_resultado(nome, f, resultado):
    raiz, convergiu, linhas = resultado
    colunas, _ = TABELAS[nome]
    print(f"\n--- Resultado: {nome} ---")
    if linhas:
        print(f"{'k':>4}" + "".join(f" {coluna:>15}" for coluna in colunas) + f" {'erro':>12}")
        for k, *valores, erro in linhas:
            print(f"{k:>4}" + "".join(f" {valor:>15.8g}" for valor in valores) + f" {erro:>12.4e}")
    else:
        print("O valor inicial informado já é raiz da função.")

    if convergiu:
        print(f"\nRaiz aproximada: x = {raiz:.10g}")
    else:
        print("\nAtenção: o método NÃO atingiu a tolerância no máximo de iterações.")
        print(f"Última aproximação: x = {raiz:.10g}")
    print(f"f(x) = {f(raiz):.6e}")
    print(f"Iterações: {len(linhas)}")
    print("-------------------")


def exibir_comparacao(f, resultados, falhas):
    print("\n--- Comparação dos métodos ---")
    print(f"{'Método':<20} {'Iterações':>9} {'Raiz':>16} {'f(raiz)':>13}  Situação")
    for nome, (raiz, convergiu, linhas) in resultados.items():
        situacao = "convergiu" if convergiu else "NÃO convergiu"
        print(f"{nome:<20} {len(linhas):>9} {raiz:>16.10g} {f(raiz):>13.4e}  {situacao}")
    for nome, motivo in falhas.items():
        print(f"{nome:<20} {'-':>9} {'-':>16} {'-':>13}  falhou: {motivo}")

    convergentes = {nome: r for nome, r in resultados.items() if r[1]}
    if not convergentes:
        print("\nNenhum método convergiu.")
        return
    menor = min(len(linhas) for _, _, linhas in convergentes.values())
    contagem = f"{menor} iteração" if menor == 1 else f"{menor} iterações"
    rapidos = [nome for nome, r in convergentes.items() if len(r[2]) == menor]
    if len(convergentes) == 1:
        print(f"\nÚnico método que convergiu: {rapidos[0]} ({contagem})")
    elif len(rapidos) == 1:
        print(f"\nMétodo mais rápido: {rapidos[0]} ({contagem})")
    else:
        print(f"\nEmpate entre os mais rápidos: {', '.join(rapidos)} ({contagem})")

    raizes = [r[0] for r in convergentes.values()]
    if max(raizes) - min(raizes) > 1e-3 * max(1.0, abs(raizes[0])):
        print("Atenção: os métodos convergiram para raízes diferentes; a comparação de "
              "rapidez só é justa quando a raiz é a mesma.")


# -------------------------------------------------------------------
# GRÁFICOS (o matplotlib é usado só para desenhar)
# -------------------------------------------------------------------
def desenhar_funcao(eixo, f, a, b, pontos=600):
    xs = [a + (b - a) * i / pontos for i in range(pontos + 1)]
    ys = []
    for x in xs:
        try:
            ys.append(f(x))
        except ValueError:
            ys.append(math.nan)  # fora do domínio: deixa um vão na curva
    if all(math.isnan(y) for y in ys):
        raise ValueError("a função não pôde ser avaliada em nenhum ponto do intervalo.")
    eixo.plot(xs, ys, color="C0", label="f(x)")
    eixo.axhline(0, color="black", linewidth=0.8)
    eixo.set_xlim(a, b)
    eixo.set_xlabel("x")
    eixo.set_ylabel("f(x)")
    eixo.grid(True, linestyle="--", alpha=0.6)


def aproximacoes(nome, resultado):
    _, coluna = TABELAS[nome]
    return [linha[coluna] for linha in resultado[2]]


def ler_intervalo_grafico(pontos):
    """Sugere um intervalo que contém todos os pontos, com uma folga nas bordas."""
    menor, maior = min(pontos), max(pontos)
    folga = 0.15 * (maior - menor) or 1.0
    a = ler_numero(f"Gráfico de x = (Enter = {menor - folga:.4g}): ", menor - folga)
    b = ler_numero(f"        até x = (Enter = {maior + folga:.4g}): ", maior + folga)
    if a >= b:
        raise ValueError("o início do gráfico deve ser menor que o fim.")
    return a, b


def plotar(f, iniciais, resultados):
    """Desenha f(x), as aproximações e a raiz; com vários métodos, também os erros."""
    import matplotlib.pyplot as plt

    pontos = list(iniciais)
    for nome, resultado in resultados.items():
        pontos += aproximacoes(nome, resultado) + [resultado[0]]
    a, b = ler_intervalo_grafico(pontos)

    comparar = len(resultados) > 1
    figura, eixos = plt.subplots(1, 2 if comparar else 1, figsize=(14 if comparar else 10, 6))
    eixo = eixos[0] if comparar else eixos
    desenhar_funcao(eixo, f, a, b)
    eixo.set_title("Gráfico de f(x) e aproximações")
    for (nome, resultado), marcador in zip(resultados.items(), "os^"):
        raiz, convergiu, linhas = resultado
        cor = f"C{list(TABELAS).index(nome) + 1}"
        xs = aproximacoes(nome, resultado)
        eixo.plot(xs, [f(x) for x in xs], marcador, color=cor, alpha=0.6,
                  label=f"{nome}: {len(xs)} iterações")
        if convergiu:
            eixo.plot(raiz, f(raiz), "*", color=cor, markersize=15, markeredgecolor="black",
                      label=f"raiz ≈ {raiz:.6g}")
        if comparar:
            erros = [(linha[0], linha[-1]) for linha in linhas if linha[-1] > 0]
            eixos[1].plot([k for k, _ in erros], [e for _, e in erros], "-" + marcador,
                          color=cor, label=nome)
    eixo.legend()
    if comparar:
        eixos[1].set_yscale("log")
        eixos[1].set_title("Erro em cada iteração")
        eixos[1].set_xlabel("iteração k")
        eixos[1].set_ylabel("erro (escala log)")
        eixos[1].grid(True, linestyle="--", alpha=0.6)
        eixos[1].legend()
    figura.tight_layout()
    plt.show()


def plotar_funcao(f, a, b):
    import matplotlib.pyplot as plt

    figura, eixo = plt.subplots(figsize=(10, 6))
    desenhar_funcao(eixo, f, a, b)
    eixo.set_title("Gráfico de f(x)")
    eixo.legend()
    figura.tight_layout()
    plt.show()


def oferecer_grafico(f, iniciais, resultados):
    if ler_sim_nao("\nDeseja plotar o gráfico? (s/n): "):
        plotar(f, iniciais, resultados)


# -------------------------------------------------------------------
# MENU
# -------------------------------------------------------------------
def opcao_bissecao():
    f = ler_funcao()
    a = ler_numero("Digite o extremo inferior a: ")
    b = ler_numero("Digite o extremo superior b: ")
    resultado = bissecao(f, a, b, *ler_parada())
    exibir_resultado(BISSECAO, f, resultado)
    avisar_descontinuidade(f, a, b, resultado)
    oferecer_grafico(f, [a, b], {BISSECAO: resultado})


def avisar_descontinuidade(f, a, b, resultado):
    # Em uma assíntota (ex.: tan(x) em pi/2) há troca de sinal, mas não há raiz.
    if abs(f(resultado[0])) > max(abs(f(a)), abs(f(b))):
        print("Atenção: |f(x)| cresceu; o ponto encontrado pode ser uma "
              "descontinuidade, e não uma raiz.")


def opcao_newton():
    f = ler_funcao()
    df = ler_derivada(f)
    x0 = ler_numero("Digite a aproximação inicial x0: ")
    resultado = newton(f, df, x0, *ler_parada())
    exibir_resultado(NEWTON, f, resultado)
    oferecer_grafico(f, [x0], {NEWTON: resultado})


def opcao_secante():
    f = ler_funcao()
    x0 = ler_numero("Digite a primeira aproximação x0: ")
    x1 = ler_numero("Digite a segunda aproximação x1: ")
    resultado = secante(f, x0, x1, *ler_parada())
    exibir_resultado(SECANTE, f, resultado)
    oferecer_grafico(f, [x0, x1], {SECANTE: resultado})


def opcao_comparar():
    f = ler_funcao()
    df = ler_derivada(f)
    print("O intervalo [a, b] é usado na bisseção e como x0 = a, x1 = b na secante.")
    a = ler_numero("Digite o extremo inferior a: ")
    b = ler_numero("Digite o extremo superior b: ")
    meio = (a + b) / 2
    x0 = ler_numero(f"Aproximação inicial x0 de Newton (Enter = (a+b)/2 = {meio:g}): ", meio)
    parada = ler_parada()

    calculos = {
        BISSECAO: lambda: bissecao(f, a, b, *parada),
        NEWTON: lambda: newton(f, df, x0, *parada),
        SECANTE: lambda: secante(f, a, b, *parada),
    }
    resultados, falhas = {}, {}
    for nome, calcular in calculos.items():
        try:
            resultados[nome] = calcular()
        except ValueError as e:  # a falha de um método não impede os demais
            falhas[nome] = e
            continue
        exibir_resultado(nome, f, resultados[nome])
        if nome == BISSECAO:
            avisar_descontinuidade(f, a, b, resultados[nome])
    exibir_comparacao(f, resultados, falhas)
    if resultados:
        oferecer_grafico(f, [a, b, x0], resultados)


def opcao_grafico():
    f = ler_funcao()
    a = ler_numero("Gráfico de x = ")
    b = ler_numero("        até x = ")
    if a >= b:
        raise ValueError("o início do gráfico deve ser menor que o fim.")
    plotar_funcao(f, a, b)


OPCOES = {
    '1': (BISSECAO, opcao_bissecao),
    '2': (NEWTON, opcao_newton),
    '3': (SECANTE, opcao_secante),
    '4': ("Comparar os três métodos (indica o mais rápido)", opcao_comparar),
    '5': ("Traçar o gráfico de f(x)", opcao_grafico),
}


def menu():
    while True:
        print("\n--- Raízes de Funções ---")
        for opcao, (nome, _) in OPCOES.items():
            print(f"{opcao}. {nome}")
        print("0. Voltar ao menu principal")

        escolha = input("Escolha uma opção: ").strip()

        if escolha == '0':
            print("Voltando ao menu principal...")
            break
        if escolha not in OPCOES:
            print("Opção inválida. Tente novamente.")
            continue

        nome, executar = OPCOES[escolha]
        print(f"\n--- {nome} ---")
        try:
            executar()
        except ValueError as e:
            print(f"\nErro: {e}")
        except ModuleNotFoundError as e:
            print(f"\nNão foi possível plotar: falta a biblioteca '{e.name}'.")

        input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    menu()
