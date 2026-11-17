"""Mostra os itens objetivos com menor taxa de acerto no Enade 2022.

O banco SQLite é aberto em modo somente leitura para localizar os cursos por
edição, área e região. Os vetores vêm do TXT original arq3, sem cruzar linhas
individuais. Cada ranking separa a área, o par de gabaritos e o bloco (FG/CE).
A posição é no vetor, começando em 1, e não o número impresso no caderno.
Participam registros TP_PRES=555; acerto é 1, erro 0, e 8/9/. ficam fora da base.
"""

import argparse
from collections import Counter
from contextlib import closing
import csv
from fractions import Fraction
import hashlib
from pathlib import Path
import sqlite3


ANO = 2022
BLOCOS = {"FG": ("OFG", 8), "CE": ("OCE", 27)}
CAMPOS = ["NU_ANO", "CO_CURSO", "TP_PRES"] + [
    campo
    for sufixo, _ in BLOCOS.values()
    for campo in (f"DS_VT_GAB_{sufixo}_FIN", f"DS_VT_ACE_{sufixo}")
]


def inteiro_positivo(valor):
    numero = int(valor)
    if numero < 1:
        raise argparse.ArgumentTypeError("informe um inteiro positivo")
    return numero


def ler_contexto(banco):
    url = banco.resolve(strict=True).as_uri() + "?mode=ro"
    consulta = """
        SELECT nu_ano, co_curso, co_grupo, co_regiao_curso
        FROM curso_edicao WHERE nu_ano = ?
    """
    with closing(sqlite3.connect(url, uri=True)) as conexao:
        contexto = {
            (ano, curso): (area, regiao)
            for ano, curso, area, regiao in conexao.execute(consulta, (ANO,))
        }
    if not contexto:
        raise ValueError("o banco não contém cursos do Enade 2022")
    return contexto


def acumular(arq3, contexto, regiao_escolhida):
    contagens = {}
    cobertura = Counter()
    with arq3.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo, delimiter=";", strict=True)
        cabecalho = next(leitor, [])
        if not set(CAMPOS) <= set(cabecalho) or len(cabecalho) != len(set(cabecalho)):
            raise ValueError("cabeçalho incompatível; use o TXT original microdados2022_arq3.txt")
        indices = [cabecalho.index(campo) for campo in CAMPOS]
        for linha in leitor:
            if len(linha) != len(cabecalho):
                raise ValueError(f"número de colunas inesperado na linha {leitor.line_num}")
            ano, curso, presenca, gab_fg, ace_fg, gab_ce, ace_ce = (
                linha[i] for i in indices
            )
            if ano != str(ANO):
                raise ValueError(f"ano diferente de {ANO} na linha {leitor.line_num}")
            chave_curso = (ANO, int(curso))
            if chave_curso not in contexto:
                raise ValueError(f"curso {curso} de {ANO} ausente no banco (linha {leitor.line_num})")
            area, regiao = contexto[chave_curso]
            if regiao_escolhida and regiao != regiao_escolhida:
                continue
            cobertura["registros"] += 1
            if presenca != "555":
                continue
            cobertura["presentes_555"] += 1
            gabaritos = (gab_fg, gab_ce)
            if any(len(gab) != n or set(gab) - set("ABCDEXZ")
                   for gab, (_, n) in zip(gabaritos, BLOCOS.values())):
                raise ValueError(f"par de gabaritos inválido na linha {leitor.line_num}")
            for (bloco, (_, tamanho)), vetor in zip(BLOCOS.items(), (ace_fg, ace_ce)):
                if not vetor:
                    cobertura[f"{bloco}_sem_vetor"] += 1
                    continue
                if len(vetor) != tamanho or set(vetor) - set("0189."):
                    raise ValueError(f"vetor de acertos {bloco} inválido na linha {leitor.line_num}")
                chave = (area, *gabaritos, bloco)
                posicoes = contagens.get(chave)
                if posicoes is None:
                    posicoes = contagens[chave] = [[0, 0, 0] for _ in range(tamanho)]
                for contagem, estado in zip(posicoes, vetor):
                    indice = 0 if estado == "1" else 1 if estado == "0" else 2
                    contagem[indice] += 1
    if not cobertura["registros"]:
        raise ValueError("nenhum registro encontrado no recorte selecionado")
    return contagens, cobertura


def apresentar(contagens, cobertura, args):
    territorio = {0: "Brasil", 2: "Nordeste"}[args.regiao]
    print(f"Enade {ANO} · {territorio} · menores taxas de acerto")
    print(f"Registros na fonte: {cobertura['registros']}; TP_PRES=555: {cobertura['presentes_555']}.")
    print(f"Entre os presentes 555, vetores ausentes: FG {cobertura['FG_sem_vetor']}; "
          f"CE {cobertura['CE_sem_vetor']}.")
    print(f"Até {args.top} posições por área, instrumento e bloco; base mínima: {args.min_validos}.")
    print("Base = acertos + erros (0/1). Excluídos = 8/9/. no vetor de acertos.")
    houve_resultado = False
    for (area, gab_fg, gab_ce, bloco), posicoes in sorted(contagens.items()):
        elegiveis = [
            (Fraction(acertos, acertos + erros), posicao, acertos, erros, excluidos)
            for posicao, (acertos, erros, excluidos) in enumerate(posicoes, 1)
            if acertos + erros >= args.min_validos
        ]
        if not elegiveis:
            continue
        houve_resultado = True
        assinatura = hashlib.sha256(f"{gab_fg}|{gab_ce}".encode("ascii")).hexdigest()[:12]
        print(f"\nÁrea {area} | Bloco {bloco} | Instrumento {assinatura}")
        print("Posição  Acertos/Base    Erros  Excluídos    Taxa")
        for taxa, posicao, acertos, erros, excluidos in sorted(elegiveis)[:args.top]:
            n_base = acertos + erros
            percentual = f"{float(100 * taxa):.2f}%".replace(".", ",")
            print(f"{posicao:>7}  {acertos:>6}/{n_base:<6} {erros:>6}  {excluidos:>9}  {percentual:>6}")
    if not houve_resultado:
        print("Nenhum item atingiu a base mínima solicitada.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--banco", type=Path, required=True, help="caminho do enade2022.db")
    parser.add_argument("--arq3", type=Path, required=True, help="caminho de microdados2022_arq3.txt")
    parser.add_argument("--regiao", type=int, choices=(0, 2), default=2, help="0: Brasil; 2: Nordeste")
    parser.add_argument("--min-validos", type=inteiro_positivo, default=30, help="base mínima por item")
    parser.add_argument("--top", type=inteiro_positivo, default=5, help="limite de posições por ranking")
    args = parser.parse_args()
    try:
        contexto = ler_contexto(args.banco)
        contagens, cobertura = acumular(args.arq3, contexto, args.regiao)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as erro:
        parser.exit(1, f"Erro: {erro}\n")
    apresentar(contagens, cobertura, args)


if __name__ == "__main__":
    main()
