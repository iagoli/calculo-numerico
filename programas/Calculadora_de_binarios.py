# Quantidade padrão de casas binárias geradas para a parte fracionária
PRECISAO_PADRAO = 16


def separar_partes(entrada, digitos_validos):
    """
    Separa a entrada em sinal, parte inteira e parte fracionária.
    Aceita tanto vírgula quanto ponto como separador decimal.
    Levanta ValueError se a entrada não for válida.
    """
    texto = entrada.strip().replace(",", ".")

    sinal = 1
    if texto.startswith("-"):
        sinal = -1
        texto = texto[1:]
    elif texto.startswith("+"):
        texto = texto[1:]

    if texto.count(".") > 1:
        raise ValueError("mais de um separador decimal")

    if "." in texto:
        parte_inteira, parte_fracionaria = texto.split(".")
    else:
        parte_inteira, parte_fracionaria = texto, ""

    # Permite entradas como ",5" ou "5,"
    parte_inteira = parte_inteira or "0"
    digitos = parte_inteira + parte_fracionaria

    if not digitos or any(d not in digitos_validos for d in digitos):
        raise ValueError("dígitos inválidos")

    return sinal, parte_inteira, parte_fracionaria


def fracao_decimal_para_binaria(fracao, precisao=PRECISAO_PADRAO):
    """
    Converte a parte fracionária decimal (0 <= fracao < 1) para binário
    pelo método das multiplicações sucessivas por 2.
    Retorna os dígitos binários e se a conversão foi exata.
    """
    digitos = []
    while fracao > 0:
        if len(digitos) == precisao:
            # A fração não terminou dentro da precisão pedida (dízima binária)
            return "".join(digitos), False
        fracao *= 2
        bit = int(fracao)
        digitos.append(str(bit))
        fracao -= bit

    return "".join(digitos) or "0", True


def fracao_binaria_para_decimal(digitos):
    """
    Converte a parte fracionária binária para decimal somando
    cada bit multiplicado por 2 elevado a uma potência negativa.
    """
    total = 0.0
    for posicao, bit in enumerate(digitos, start=1):
        total += int(bit) * 2 ** (-posicao)
    return total


def formatar(texto_numero, sinal):
    """Aplica o sinal e usa vírgula como separador decimal na saída."""
    return ("-" if sinal < 0 else "") + texto_numero.replace(".", ",")


def decimal_para_binario():
    print("\n--- Decimal para Binário ---")
    entrada = input("Digite um número decimal (use vírgula para as casas decimais) (ou 'v' para voltar): ")

    if entrada.lower() == 'v':
        return

    try:
        sinal, parte_inteira, parte_fracionaria = separar_partes(entrada, "0123456789")

        # O 'b' dentro da f-string formata para binário
        inteiro_binario = f"{int(parte_inteira):b}"

        if parte_fracionaria:
            fracao = float("0." + parte_fracionaria)
            fracao_binaria, exata = fracao_decimal_para_binaria(fracao)
            numero_binario = f"{inteiro_binario}.{fracao_binaria}"
        else:
            numero_binario = inteiro_binario
            exata = True

        print(f"Resultado: Decimal {formatar(parte_inteira + ('.' + parte_fracionaria if parte_fracionaria else ''), sinal)}"
              f" = Binário {formatar(numero_binario, sinal)}")

        if not exata:
            print(f"Obs.: a parte fracionária é uma dízima binária; "
                  f"resultado truncado em {PRECISAO_PADRAO} casas.")

        input("\nPressione Enter para continuar...")
    except ValueError:
        print(f"Erro: '{entrada}' não é um número decimal válido.")
        input("\nPressione Enter para continuar...")


def binario_para_decimal():
    print("\n--- Binário para Decimal ---")
    entrada = input("Digite um número binário (apenas 0s e 1s, use vírgula para as casas fracionárias) (ou 'v' para voltar): ")

    if entrada.lower() == 'v':
        return

    try:
        sinal, parte_inteira, parte_fracionaria = separar_partes(entrada, "01")

        # O '2' indica que a entrada está na base 2 (binário)
        numero_decimal = int(parte_inteira, 2)

        if parte_fracionaria:
            numero_decimal += fracao_binaria_para_decimal(parte_fracionaria)
            # Cada casa binária vale no máximo uma casa decimal a mais
            texto_decimal = f"{numero_decimal:.{len(parte_fracionaria)}f}"
        else:
            texto_decimal = str(numero_decimal)

        print(f"Resultado: Binário {formatar(parte_inteira + ('.' + parte_fracionaria if parte_fracionaria else ''), sinal)}"
              f" = Decimal {formatar(texto_decimal, sinal)}")
        input("\nPressione Enter para continuar...")
    except ValueError:
        print(f"Erro: '{entrada}' não é um binário válido (use apenas 0 e 1).")
        input("\nPressione Enter para continuar...")


def main():
    while True:
        # Limpa a tela (opcional, printando linhas vazias para simplicidade)
        print("\n" * 2)
        print("=====================================")
        print("      CONVERSOR DE BASES NUMÉRICAS   ")
        print("=====================================")
        print("1. Decimal para Binário")
        print("2. Binário para Decimal")
        print("0. Voltar ao menu principal")
        print("=====================================")

        opcao = input("Escolha uma opção: ").lower()

        if opcao == '1':
            decimal_para_binario()
        elif opcao == '2':
            binario_para_decimal()
        elif opcao in ("0", "s", "sair"):
            print("Voltando ao menu principal...")
            break
        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
