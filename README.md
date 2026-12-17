# Projeto de Cálculo Numérico

> Projeto acadêmico desenvolvido em Python, abordando os principais algoritmos e métodos numéricos estudados na disciplina de Cálculo Numérico.

Este projeto centraliza, através de um menu principal (`main.py`), diversas ferramentas de cálculo numérico. Cada arquivo `.py` funciona como um módulo independente que resolve um conjunto específico de problemas.

```
Projeto_de_Calculo_Numerico/
├── main.py                       # menu principal (escolhe o programa)
├── rodar.sh                      # atalho: roda o main.py com a .venv
├── requirements.txt
└── programas/
    ├── Calculadora_de_binarios.py   # 1. conversão decimal <-> binário
    ├── Decomposicao.py              # 2. sistemas lineares (Gauss / LU)
    ├── Interpolacao.py              # 3. interpolação polinomial + erro
    ├── Ajustes_de_curvas.py         # 4. ajuste de curvas + gráficos
    ├── Integracao_numerica.py       # 5. integração numérica (Trapézio / Simpson)
    ├── Equacoes_diferenciais.py     # 6. EDOs (Euler, RK2, RK4, sistemas)
    └── Raizes_de_funcoes.py         # 7. raízes (Bisseção, Newton, Secante)
```

**Navegação:** o primeiro menu escolhe o programa; em seguida aparece o menu
próprio dele. Em qualquer programa, `0` (ou `Ctrl+C`) volta ao menu principal.

## 🛠️ Tecnologias Utilizadas
* **Python 3**
* **NumPy:** Para cálculos matriciais e manipulação de arrays.
* **Matplotlib:** Para a plotagem dos gráficos (ajuste de curvas, EDOs e raízes).
* **SymPy:** *(opcional)* Para o cálculo simbólico da derivada no limite do erro de truncamento. Sem ela o restante do projeto continua funcionando; apenas esse cálculo fica indisponível.

## 🏃 Como Executar

1.  Clone este repositório para sua máquina local.
2.  Certifique-se de ter as bibliotecas necessárias instaladas:
    ```bash
    pip install -r requirements.txt
    ```
    Em distribuições baseadas em Debian/Ubuntu o `pip` do sistema é bloqueado (PEP 668). Use os pacotes da distribuição:
    ```bash
    sudo apt install python3-numpy python3-matplotlib python3-sympy
    ```
    ou um ambiente virtual:
    ```bash
    python3 -m venv .venv
    .venv/bin/pip install numpy matplotlib sympy
    ```
3.  Execute o arquivo principal:
    ```bash
    ./rodar.sh          # usa a .venv automaticamente
    # ou
    python3 main.py
    ```
4.  Siga as instruções do menu para escolher o módulo e o método desejado.

## 📖 Módulos e Funcionalidades

O projeto é dividido nos seguintes módulos:

### 1. Ajustes de Curvas (`programas/Ajustes_de_curvas.py`)
Módulo focado em encontrar curvas que melhor se ajustam a um conjunto de pontos.

* **Regressão Linear (Grau 1):** Cálculo manual pelos Mínimos Quadrados.
* **Regressão Polinomial (Grau 'm'):** Ajuste polinomial de grau 'm' usando `numpy.polyfit`.
* **Interpolação Linear (2 pontos):** Cálculo da reta que passa por dois pontos exatos.
* **Plotagem:** Geração de gráficos de dispersão e da curva ajustada.

### 2. Resolução de Sistemas Lineares (`programas/Decomposicao.py`)
Módulo para encontrar a solução de sistemas lineares `Ax = b`.

* **Eliminação de Gauss:** Com e sem pivotação parcial.
* **Decomposição LU:** Com e sem pivotação parcial (método Doolittle).
* **Cálculo de Resíduo:** Verifica a precisão da solução encontrada (`b - Ax`).
* **Entrada guiada:** A matriz é exibida e atualizada na tela a cada linha digitada; entradas inválidas são recusadas sem apagar o que já foi preenchido, com os comandos `'v'` (sair sem salvar) e `'r'` (recomeçar com outra ordem).

### 3. Interpolação Polinomial (`programas/Interpolacao.py`)
Módulo para encontrar o polinômio que passa exatamente por um conjunto de pontos.

* **Método de Lagrange**
* **Método de Newton (Diferenças Divididas):** Para pontos com espaçamento qualquer.
* **Método de Gregory-Newton (Diferenças Finitas):** Otimizado para pontos igualmente espaçados.
* **Cálculo do Limite do Erro:** Calcula automaticamente o limite superior do erro de truncamento usando a derivada (n+1) da função original (via SymPy).

### 4. Calculadora de Binários (`programas/Calculadora_de_binarios.py`)
Módulo de conversão entre as bases decimal e binária.

* **Decimal → Binário:** Divisões sucessivas para a parte inteira e multiplicações sucessivas por 2 para a parte fracionária.
* **Binário → Decimal:** Soma das potências de 2, incluindo as potências negativas da parte fracionária.
* **Números com vírgula:** Aceita vírgula ou ponto como separador decimal e avisa quando a fração resulta em uma dízima binária.

### 5. Integração Numérica (`programas/Integracao_numerica.py`)
Módulo para aproximar integrais definidas, a partir de uma função `f(x)` ou de uma tabela de pontos igualmente espaçados.

* **Regra do Trapézio:** Para qualquer `n ≥ 1`.
* **Regra de 1/3 de Simpson:** Para `n` múltiplo de 2.
* **Regra de 3/8 de Simpson:** Para `n` múltiplo de 3.
* **Forma composta:** As regras simples são obtidas com `n` = 1, 2 e 3, respectivamente.

### 6. Equações Diferenciais Ordinárias (`programas/Equacoes_diferenciais.py`)
Módulo para resolver problemas de valor inicial (PVI), com o cálculo feito passo a passo em laços `for`.

* **Método de Euler**
* **Runge-Kutta de 2ª Ordem:** Variantes de Heun, Ponto Médio e Ralston.
* **Runge-Kutta de 4ª Ordem:** Aceita uma EDO, um sistema de `m` EDOs (uma condição inicial para cada equação) ou uma EDO de ordem `n`, convertida automaticamente em sistema.
* **Comparação:** Euler × RK2 × RK4 lado a lado, com erro em relação à solução exata (opcional).
* **Gráficos:** Ao final dos cálculos o programa pergunta se deve plotar a solução (com plano de fase para sistemas); respondendo `n`, sai do programa.

### 7. Raízes de Funções (`programas/Raizes_de_funcoes.py`)
Módulo para aproximar raízes de `f(x) = 0`, com todas as iterações calculadas no próprio código e exibidas em tabela.

* **Método da Bisseção:** Exige um intervalo `[a, b]` com `f(a)·f(b) < 0`.
* **Método de Newton:** Usa a derivada `f'(x)` digitada ou, se deixada em branco, uma aproximação por diferença central.
* **Método da Secante:** Usa duas aproximações iniciais e dispensa a derivada.
* **Comparação:** Roda os três métodos com os mesmos dados, mostra as iterações de cada um e indica o mais rápido (menor número de iterações).
* **Gráficos:** Curva de `f(x)` com as aproximações e a raiz; na comparação, também o erro por iteração.
* **Critério de parada:** Erro menor que a tolerância (`(b - a)/2` na bisseção, `|x(k+1) - x(k)|` nos demais) ou máximo de iterações.
