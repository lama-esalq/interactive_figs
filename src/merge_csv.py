#!/usr/bin/env python3
"""
Faz merge de dois CSVs baseado em uma coluna-chave (CatalogNumber),
atualizando apenas as colunas especificadas em um arquivo de lista.

Uso:
    python merge_csv.py <csv_original> <csv_atualizacao> <colunas.txt> <csv_saida>
"""

import csv
import sys
from pathlib import Path

# ---------- ENCODING ----------
ENCODINGS_CANDIDATOS = ["utf-8-sig", "utf-8", "cp1252", "latin-1"]

def detectar_encoding(caminho: Path) -> str:
    """
    Tenta decodificar o arquivo inteiro com cada encoding candidato.
    Retorna o primeiro que funcionar. 'latin-1' nunca falha (fallback final).
    """
    dados = caminho.read_bytes()
    for enc in ENCODINGS_CANDIDATOS:
        try:
            dados.decode(enc)
            return enc
        except UnicodeDecodeError:
            continue
    return "utf-8"

def abrir_texto(caminho: Path, encoding: str):
    return open(caminho, "r", encoding=encoding, newline="")

# ---------- SEPARADOR ----------
def detectar_separador(caminho: Path, encoding: str) -> str:
    with abrir_texto(caminho, encoding) as f:
        amostra = f.read(4096)
    if not amostra:
        return ","
    primeira = amostra.splitlines()[0]
    if primeira.count(";") >= primeira.count(","):
        return ";"
    return ","

# ---------- VALORES VAZIOS ----------
def valor_vazio(valor) -> bool:
    if valor is None:
        return True
    v = str(valor).strip()
    return v == "" or v.upper() in {"NA", "N/A", "NULL", "NAN", "NONE"}

# ---------- LISTA DE COLUNAS ----------
def carregar_colunas(caminho: Path):
    enc = detectar_encoding(caminho)
    colunas = []
    with abrir_texto(caminho, enc) as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha.startswith("#"):
                continue
            colunas.append(linha)
    return colunas, enc

# ---------- MAIN ----------
def main():
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)

    csv_original = Path(sys.argv[1])
    csv_atualizacao = Path(sys.argv[2])
    lista_colunas = Path(sys.argv[3])
    csv_saida = Path(sys.argv[4])

    CHAVE = "CatalogNumber"

    # Detecta encodings
    enc_orig = detectar_encoding(csv_original)
    enc_atual = detectar_encoding(csv_atualizacao)
    colunas_atualizar, enc_cols = carregar_colunas(lista_colunas)

    #print(f"Encoding original    : {enc_orig}")
    #print(f"Encoding atualização : {enc_atual}")
    #print(f"Encoding lista       : {enc_cols}")

    if not colunas_atualizar:
        print("Nenhuma coluna para atualizar foi encontrada no arquivo de lista.")
        sys.exit(1)

    sep_orig = detectar_separador(csv_original, enc_orig)
    sep_atual = detectar_separador(csv_atualizacao, enc_atual)
    print(f"Separador original    : '{sep_orig}'")
    print(f"Separador atualização : '{sep_atual}'")
    print(f"Colunas a atualizar   : {colunas_atualizar}")

    # -------- Lê atualização --------
    atualizacoes = {}
    with abrir_texto(csv_atualizacao, enc_atual) as f:
        reader = csv.DictReader(f, delimiter=sep_atual)
        if reader.fieldnames is None:
            print("CSV de atualização vazio.")
            sys.exit(1)
        if CHAVE not in reader.fieldnames:
            print(f"ERRO: coluna '{CHAVE}' não encontrada no CSV de atualização.")
            print(f"Colunas encontradas: {reader.fieldnames}")
            sys.exit(1)

        faltantes = [c for c in colunas_atualizar if c not in reader.fieldnames]
        if faltantes:
            print(f"AVISO: colunas ausentes no CSV de atualização (serão ignoradas): {faltantes}")
        colunas_validas = [c for c in colunas_atualizar if c in reader.fieldnames]

        for row in reader:
            chave = (row.get(CHAVE) or "").strip()
            if not chave:
                continue
            atualizacoes[chave] = {c: row.get(c) for c in colunas_validas}

    print(f"Registros carregados do CSV de atualização: {len(atualizacoes)}")

    # -------- Lê original + escreve saída --------
    with abrir_texto(csv_original, enc_orig) as f_in, \
         open(csv_saida, "w", encoding="utf-8-sig", newline="") as f_out:

        reader = csv.DictReader(f_in, delimiter=sep_orig)
        if reader.fieldnames is None:
            print("CSV original vazio.")
            sys.exit(1)
        if CHAVE not in reader.fieldnames:
            print(f"ERRO: coluna '{CHAVE}' não encontrada no CSV original.")
            print(f"Colunas encontradas: {reader.fieldnames}")
            sys.exit(1)

        writer = csv.DictWriter(f_out, fieldnames=reader.fieldnames, delimiter=",")
        writer.writeheader()

        total_linhas = 0
        linhas_atualizadas = 0
        colunas_contadas = {c: 0 for c in colunas_atualizar}

        for row in reader:
            total_linhas += 1
            chave = (row.get(CHAVE) or "").strip()

            if chave in atualizacoes:
                atualizou_esta_linha = False
                for col in colunas_atualizar:
                    if col not in atualizacoes[chave]:
                        continue
                    novo_valor = atualizacoes[chave][col]
                    if not valor_vazio(novo_valor):
                        row[col] = novo_valor
                        colunas_contadas[col] += 1
                        atualizou_esta_linha = True
                if atualizou_esta_linha:
                    linhas_atualizadas += 1

            writer.writerow(row)

    print(f"\nConcluído!")
    print(f"Linhas processadas no original: {total_linhas}")
    print(f"Linhas efetivamente atualizadas: {linhas_atualizadas}")
    for col, n in colunas_contadas.items():
        print(f"  - '{col}' atualizada em {n} linha(s)")
    print(f"Arquivo gerado: {csv_saida}")


if __name__ == "__main__":
    main()
