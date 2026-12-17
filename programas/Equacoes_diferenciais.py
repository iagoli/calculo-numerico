import math

FUNCOES = {nome: valor for nome, valor in vars(math).items() if not nome.startswith("_")}
FUNCOES.update(abs=abs, ln=math.log, sen=math.sin, tg=math.tan)

VARIANTES_RK2 = {
    '1': ("Heun (Euler melhorado)", 1 / 2,
          "k2 = f(xj + h, yj + h·k1)", "yj+1 = yj + (h/2)·(k1 + k2)"),
    '2': ("Ponto Médio (Euler modificado)", 1.0,
          "k2 = f(xj + h/2, yj + (h/2)·k1)", "yj+1 = yj + h·k2"),
    '3': ("Ralston", 2 / 3,
          "k2 = f(xj + 3h/4, yj + (3h/4)·k1)", "yj+1 = yj + (h/3)·(k1 + 2·k2)"),
}


def compilar(expressao):
    texto = expressao.strip().replace("^", "**")
    if not texto:
        raise ValueError("expressão vazia.")
    try:
        return texto, compile(texto, "<expressão>", "eval")
    except SyntaxError as e:
        raise ValueError(f"expressão inválida '{texto}'.") from e


def avaliar(expressao, variaveis):
    texto, codigo = expressao
    ambiente = dict(FUNCOES)
    ambiente.update(variaveis)
    try:
        valor = float(eval(codigo, {"__builtins__": {}}, ambiente))
    except (ValueError, ArithmeticError, NameError, TypeError) as e:
        raise ValueError(f"não foi possível avaliar '{texto}' ({e}).") from e
    if not math.isfinite(valor):
        raise ValueError(f"'{texto}' não resulta em um número finito.")
    return valor


def ler_numero(mensagem):
    return avaliar(compilar(input(mensagem)), {})


def ler_inteiro(mensagem, minimo):
    valor = ler_numero(mensagem)
    if valor != int(valor) or valor < minimo:
        raise ValueError(f"informe um número inteiro maior ou igual a {minimo}.")
    return int(valor)


def ler_sim_nao(mensagem, padrao):
    resposta = input(mensagem).strip().lower()
    if not resposta:
        return padrao
    return resposta in ("s", "sim")


def combinar(y, coeficientes, vetores):
    resultado = []
    for i in range(len(y)):
        soma = y[i]
        for c, v in zip(coeficientes, vetores):
            soma += c * v[i]
        resultado.append(soma)
    return resultado


def norma_euclidiana(v):
    soma = 0.0
    for vi in v:
        soma += vi * vi
    return soma ** 0.5


def formatar_vetor(v):
    if len(v) == 1:
        return f"{v[0]:.6f}"
    texto = ""
    for i in range(len(v)):
        texto += ("" if i == 0 else ", ") + f"{v[i]:.6f}"
    return "(" + texto + ")"


class Problema:
    def __init__(self, expressoes, nomes, apelido_y, x0, y0, exatas=None):
        self.expressoes = [compilar(e) for e in expressoes]
        self.nomes = nomes
        self.apelido_y = apelido_y
        self.m = len(expressoes)
        self.x0 = x0
        self.y0 = y0
        self.exatas = exatas if exatas is not None else [None] * self.m

    def variaveis(self, x, y):
        variaveis = {"x": x, "t": x}
        for i in range(self.m):
            variaveis[f"y{i + 1}"] = y[i]
        if self.apelido_y:
            variaveis["y"] = y[0]
        return variaveis

    def f(self, x, y):
        variaveis = self.variaveis(x, y)
        derivadas = []
        for expressao in self.expressoes:
            derivadas.append(avaliar(expressao, variaveis))
        return derivadas

    def exata(self, i, x):
        if self.exatas[i] is None:
            return None
        return avaliar(self.exatas[i], {"x": x, "t": x})

    def tem_exata(self):
        for exata in self.exatas:
            if exata is not None:
                return True
        return False


def passo_euler(problema, x, y, h):
    k1 = problema.f(x, y)
    return combinar(y, [h], [k1]), [("k1 = f(xj, yj)", k1)]


def criar_passo_rk2(a2, rotulo_k2):
    a1 = 1 - a2
    p = 1 / (2 * a2)

    def passo_rk2(problema, x, y, h):
        k1 = problema.f(x, y)
        k2 = problema.f(x + p * h, combinar(y, [p * h], [k1]))
        return combinar(y, [a1 * h, a2 * h], [k1, k2]), [("k1 = f(xj, yj)", k1), (rotulo_k2, k2)]

    return passo_rk2


def passo_rk4(problema, x, y, h):
    k1 = problema.f(x, y)
    k2 = problema.f(x + h / 2, combinar(y, [h / 2], [k1]))
    k3 = problema.f(x + h / 2, combinar(y, [h / 2], [k2]))
    k4 = problema.f(x + h, combinar(y, [h], [k3]))
    novo = combinar(y, [h / 6, h / 3, h / 3, h / 6], [k1, k2, k3, k4])
    return novo, [
        ("k1 = f(xj, yj)", k1),
        ("k2 = f(xj + h/2, yj + (h/2)·k1)", k2),
        ("k3 = f(xj + h/2, yj + (h/2)·k2)", k3),
        ("k4 = f(xj + h, yj + h·k3)", k4),
    ]


METODO_EULER = ("Método de Euler", passo_euler, "yj+1 = yj + h·k1")
METODO_RK4 = ("Runge-Kutta de 4ª Ordem", passo_rk4, "yj+1 = yj + (h/6)·(k1 + 2·k2 + 2·k3 + k4)")


def metodo_rk2(opcao):
    nome, a2, rotulo_k2, formula = VARIANTES_RK2[opcao]
    return (f"Runge-Kutta de 2ª Ordem - {nome}", criar_passo_rk2(a2, rotulo_k2), formula)


def resolver(problema, metodo, h, n, detalhar):
    nome, passo, formula = metodo
    xs = [problema.x0]
    ys = [list(problema.y0)]
    if detalhar:
        print(f"\n=== {nome}: cálculo passo a passo ===")
        print(f"Fórmula: {formula}")
    for j in range(n):
        y_novo, etapas = passo(problema, xs[j], ys[j], h)
        xs.append(problema.x0 + (j + 1) * h)
        ys.append(y_novo)
        if detalhar:
            print(f"\nPasso j = {j}:  x{j} = {xs[j]:.6f}   y{j} = {formatar_vetor(ys[j])}")
            for rotulo, valor in etapas:
                print(f"    {rotulo:<36} = {formatar_vetor(valor)}")
            print(f"    y{j + 1} = {formatar_vetor(y_novo)}   (x{j + 1} = {xs[j + 1]:.6f})")
    return xs, ys


def ler_equacoes():
    print("\nTipo de problema:")
    print("1. EDO de 1ª ordem      y' = f(x, y)")
    print("2. Sistema de m EDOs    yi' = fi(x, y1, ..., ym)")
    print("3. EDO de ordem n       y^(n) = f(x, y1, ..., yn), com y1 = y, y2 = y', y3 = y'', ...")
    tipo = input("Escolha: ").strip()
    if tipo == '1':
        return [input("y' = f(x, y) = ")], ["y"], True
    if tipo == '2':
        m = ler_inteiro("Número de equações do sistema m: ", 2)
        expressoes = []
        nomes = []
        for i in range(1, m + 1):
            expressoes.append(input(f"y{i}' = f{i}(x, y1, ..., y{m}) = "))
            nomes.append(f"y{i}")
        return expressoes, nomes, False
    if tipo == '3':
        n = ler_inteiro("Ordem n da EDO: ", 2)
        f = input(f"y^({n}) = f(x, y1, ..., y{n}) = ")
        expressoes = []
        nomes = ["y"]
        for i in range(2, n + 1):
            expressoes.append(f"y{i}")
            nomes.append("y" + "'" * (i - 1) if i <= 4 else f"y^({i - 1})")
        expressoes.append(f)
        print("Sistema equivalente de 1ª ordem:")
        for i in range(n):
            print(f"    y{i + 1}' = {expressoes[i]}")
        return expressoes, nomes, True
    raise ValueError("tipo de problema inválido.")


def ler_condicoes_iniciais(nomes):
    x0 = ler_numero("x0 (valor inicial de x): ")
    print("Condições iniciais de cada EDO do sistema:")
    y0 = []
    for nome in nomes:
        y0.append(ler_numero(f"    {nome}({x0:g}) = "))
    return x0, y0


def ler_intervalo(x0):
    xf = ler_numero("xf (valor final de x): ")
    h = ler_numero("Passo h: ")
    if xf <= x0 or h <= 0:
        raise ValueError("é preciso xf > x0 e h > 0.")
    n = round((xf - x0) / h)
    if n < 1 or abs(n * h - (xf - x0)) > 1e-9 * max(1.0, abs(xf - x0)):
        raise ValueError(f"h = {h:g} não divide o intervalo [{x0:g}, {xf:g}] em partes iguais.")
    return (xf - x0) / n, n


def ler_exatas(nomes):
    print("Solução exata em função de x (opcional, Enter para pular):")
    exatas = []
    for nome in nomes:
        texto = input(f"    {nome}(x) = ").strip()
        exatas.append(compilar(texto) if texto else None)
    return exatas


def ler_problema():
    expressoes, nomes, apelido_y = ler_equacoes()
    problema = Problema(expressoes, nomes, apelido_y, 0.0, [0.0] * len(expressoes))
    problema.x0, problema.y0 = ler_condicoes_iniciais(nomes)
    h, n = ler_intervalo(problema.x0)
    problema.exatas = ler_exatas(nomes)
    return problema, h, n


def exibir_tabela(problema, nome_metodo, xs, ys):
    print(f"\n--- Resultado: {nome_metodo} ---")
    cabecalho = f"{'j':>4} {'x':>12}"
    for i, nome in enumerate(problema.nomes):
        cabecalho += f" {nome:>14}"
        if problema.exatas[i] is not None:
            cabecalho += f" {nome + ' exata':>14} {'|erro|':>12}"
    print(cabecalho)
    for j in range(len(xs)):
        linha = f"{j:>4} {xs[j]:>12.6f}"
        for i in range(problema.m):
            linha += f" {ys[j][i]:>14.6f}"
            exata = problema.exata(i, xs[j])
            if exata is not None:
                linha += f" {exata:>14.6f} {abs(exata - ys[j][i]):>12.4e}"
        print(linha)

    print(f"\nSolução aproximada em x = {xs[-1]:.6f}:")
    for i, nome in enumerate(problema.nomes):
        print(f"    {nome} ≈ {ys[-1][i]:.8f}")
    if problema.tem_exata():
        erros = []
        for i in range(problema.m):
            exata = problema.exata(i, xs[-1])
            if exata is not None:
                erros.append(exata - ys[-1][i])
        print(f"Erro global em x = {xs[-1]:.6f}: ‖e‖₂ = {norma_euclidiana(erros):.6e}")


def exibir_comparacao(problema, resultados):
    xs = resultados[0][1]
    for i, nome in enumerate(problema.nomes):
        tem_exata = problema.exatas[i] is not None
        print(f"\n--- Comparação dos métodos: {nome} ---")
        cabecalho = f"{'j':>4} {'x':>10}"
        for rotulo, _, _ in resultados:
            cabecalho += f" {rotulo:>14}"
        if tem_exata:
            cabecalho += f" {'Exata':>14}"
            for rotulo, _, _ in resultados:
                cabecalho += f" {'|e ' + rotulo + '|':>12}"
        print(cabecalho)
        maximos = [0.0] * len(resultados)
        for j in range(len(xs)):
            linha = f"{j:>4} {xs[j]:>10.4f}"
            for _, _, ys in resultados:
                linha += f" {ys[j][i]:>14.6f}"
            if tem_exata:
                exata = problema.exata(i, xs[j])
                linha += f" {exata:>14.6f}"
                for t, (_, _, ys) in enumerate(resultados):
                    erro = abs(exata - ys[j][i])
                    if erro > maximos[t]:
                        maximos[t] = erro
                    linha += f" {erro:>12.4e}"
            print(linha)
        if tem_exata:
            print("Erro máximo:", end="")
            for t, (rotulo, _, _) in enumerate(resultados):
                print(f"   {rotulo} = {maximos[t]:.4e}", end="")
            print()


def opcao_metodo(obter_metodo):
    metodo = obter_metodo()
    print(f"\n--- {metodo[0]} ---")
    problema, h, n = ler_problema()
    detalhar = ler_sim_nao("Exibir o cálculo passo a passo? (S/n): ", True)
    xs, ys = resolver(problema, metodo, h, n, detalhar)
    exibir_tabela(problema, metodo[0], xs, ys)
    return lambda: plotar_solucoes(problema, [(metodo[0], xs, ys)])


def escolher_rk2():
    print("\nVariante do Runge-Kutta de 2ª Ordem:")
    for opcao, (nome, _, _, formula) in VARIANTES_RK2.items():
        print(f"{opcao}. {nome:<32} {formula}")
    opcao = input("Escolha: ").strip()
    if opcao not in VARIANTES_RK2:
        raise ValueError("variante inválida.")
    return metodo_rk2(opcao)


def opcao_comparar():
    print("\n--- Comparação: Euler × RK2 (Heun) × RK4 ---")
    problema, h, n = ler_problema()
    detalhar = ler_sim_nao("Exibir o cálculo passo a passo de cada método? (s/N): ", False)
    resultados = []
    for rotulo, metodo in (("Euler", METODO_EULER), ("RK2", metodo_rk2('1')), ("RK4", METODO_RK4)):
        xs, ys = resolver(problema, metodo, h, n, detalhar)
        resultados.append((rotulo, xs, ys))
    exibir_comparacao(problema, resultados)
    return lambda: plotar_solucoes(problema, resultados)


def curva_exata(problema, i, x_inicial, x_final, pontos=400):
    xs = []
    ys = []
    for k in range(pontos + 1):
        x = x_inicial + (x_final - x_inicial) * k / pontos
        try:
            y = problema.exata(i, x)
        except ValueError:
            continue
        xs.append(x)
        ys.append(y)
    return xs, ys


def plotar_solucoes(problema, resultados):
    import matplotlib.pyplot as plt

    fase = problema.m >= 2
    figura, eixos = plt.subplots(1, 2 if fase else 1, figsize=(14 if fase else 10, 6))
    eixo = eixos[0] if fase else eixos
    marcadores = ['o', 's', '^', 'd']
    estilos = ['--', '-.', ':', '-']
    x_inicial = resultados[0][1][0]
    x_final = resultados[0][1][-1]

    for i, nome in enumerate(problema.nomes):
        for t, (rotulo, xs, ys) in enumerate(resultados):
            cor = f"C{i}" if problema.m > 1 else f"C{t}"
            eixo.plot(xs, [y[i] for y in ys], linestyle=estilos[t % 4], color=cor,
                      marker=marcadores[t % 4] if len(xs) <= 60 else None, markersize=5,
                      label=f"{nome} ({rotulo})")
        if problema.exatas[i] is not None:
            xs_exata, ys_exata = curva_exata(problema, i, x_inicial, x_final)
            eixo.plot(xs_exata, ys_exata, color="black" if problema.m == 1 else f"C{i}",
                      linewidth=1.5, alpha=0.7, label=f"{nome} (exata)")
    eixo.set_title("Solução numérica da EDO")
    eixo.set_xlabel("x")
    eixo.set_ylabel("y(x)")
    eixo.legend()
    eixo.grid(True, linestyle='--', alpha=0.6)

    if fase:
        plano = eixos[1]
        for t, (rotulo, xs, ys) in enumerate(resultados):
            plano.plot([y[0] for y in ys], [y[1] for y in ys], linestyle=estilos[t % 4],
                       color=f"C{t}", marker=marcadores[t % 4] if len(xs) <= 60 else None,
                       markersize=4, label=rotulo)
        if problema.exatas[0] is not None and problema.exatas[1] is not None:
            _, y1 = curva_exata(problema, 0, x_inicial, x_final)
            _, y2 = curva_exata(problema, 1, x_inicial, x_final)
            if len(y1) == len(y2):
                plano.plot(y1, y2, color="black", alpha=0.7, label="exata")
        plano.plot(problema.y0[0], problema.y0[1], 'ro', label="condição inicial")
        plano.set_title(f"Plano de fase: {problema.nomes[0]} × {problema.nomes[1]}")
        plano.set_xlabel(problema.nomes[0])
        plano.set_ylabel(problema.nomes[1])
        plano.legend()
        plano.grid(True, linestyle='--', alpha=0.6)

    figura.tight_layout()
    plt.show()


OPCOES = {
    '1': ("Método de Euler", lambda: opcao_metodo(lambda: METODO_EULER)),
    '2': ("Método de Runge-Kutta de 2ª Ordem", lambda: opcao_metodo(escolher_rk2)),
    '3': ("Método de Runge-Kutta de 4ª Ordem (EDO ou sistema)", lambda: opcao_metodo(lambda: METODO_RK4)),
    '4': ("Comparar Euler, RK2 e RK4", opcao_comparar),
}


def menu():
    while True:
        print("\n--- Equações Diferenciais Ordinárias ---")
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

        try:
            plotar = OPCOES[escolha][1]()
        except ValueError as e:
            print(f"\nErro: {e}")
            continue

        if not ler_sim_nao("\nDeseja plotar o gráfico da solução? (s/n): ", False):
            print("Saindo do programa de Equações Diferenciais...")
            break
        try:
            plotar()
        except ModuleNotFoundError as e:
            print(f"\nNão foi possível plotar: falta a biblioteca '{e.name}'.")
        except ValueError as e:
            print(f"\nErro ao plotar: {e}")


if __name__ == "__main__":
    menu()
