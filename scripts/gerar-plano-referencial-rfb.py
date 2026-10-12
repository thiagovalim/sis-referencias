"""Gera dados/plano-referencial-rfb.csv (sis-referencias) a partir das Tabelas Dinâmicas da ECF.

Fonte oficial: gov.br/sped › ECF › Manuais e documentos técnicos › "Tabelas Dinâmicas e Planos de Contas
Referenciais" (xlsx). O Manual da ECD (leiaute 9, §1.17) manda usar os planos da ECF (L100/L300/P100/P150/U100/U150).
Mapa COD_PLAN_REF (0000.COD_PLAN_REF da ECD) → abas da ECF.
Uso: python3 -I gerar-plano-referencial-rfb.py <xlsx> <saida.csv> <pasta-openpyxl>
"""
import sys, csv, io
sys.path.insert(0, sys.argv[3])
import openpyxl

PLANOS = {  # COD_PLAN_REF: (patrimoniais, resultado)
    1: ("L100A", "L300A"),   # PJ em Geral – Lucro Real
    2: ("P100A", "P150A"),   # PJ em Geral – Lucro Presumido
    3: ("L100B", "L300B"),   # Financeiras – Lucro Real
    4: ("L100C", "L300C"),   # Seguradoras – Lucro Real
    5: ("U100A", "U150A"),   # Imunes e Isentas em Geral
    6: ("U100B", "U150B"),   # Imunes e Isentas – Financeiras
    7: ("U100C", "U150C"),   # Imunes e Isentas – Seguradoras
    8: ("U100D", "U150D"),   # Entidades Fechadas de Previdência Complementar
    9: ("U100E", "U150E"),   # Partidos Políticos
    10: ("P100B", "P150B"),  # Financeiras – Lucro Presumido
}

def limpo(v):
    return "" if v is None else str(v).strip()

def natureza(v):
    v = limpo(v).lstrip("0")
    return v if v else "0"

wb = openpyxl.load_workbook(sys.argv[1], read_only=True)
saida = io.StringIO()
w = csv.writer(saida, delimiter=";", quoting=csv.QUOTE_MINIMAL, lineterminator="\r\n")
w.writerow(["Plano", "Codigo", "Descricao", "DtIni", "DtFim", "Tipo", "ContaSuperior", "Nivel", "Natureza", "Orientacoes"])
total = 0
for plano, abas in PLANOS.items():
    vistos = set()
    for aba in abas:
        ws = wb[aba]
        linhas = list(ws.iter_rows(values_only=True))
        cab = [limpo(c).upper() for c in linhas[0]]
        assert cab[:8] == ["CÓDIGO", "DESCRIÇÃO", "DT_INI", "DT_FIM", "TIPO", "CONTA SUPERIOR", "NÍVEL", "NATUREZA"], (aba, cab)
        tem_orient = len(cab) > 8 and cab[8] == "ORIENTAÇÕES"
        for r in linhas[1:]:
            codigo = limpo(r[0])
            if not codigo:
                continue
            chave = (codigo, limpo(r[2]))
            if chave in vistos:
                continue
            vistos.add(chave)
            orient = limpo(r[8]) if tem_orient else ""
            w.writerow([plano, codigo, limpo(r[1]), limpo(r[2]), limpo(r[3]), limpo(r[4]).upper(),
                        limpo(r[5]), limpo(r[6]), natureza(r[7]), orient])
            total += 1
with open(sys.argv[2], "w", encoding="utf-8-sig", newline="") as f:
    f.write(saida.getvalue())
print("linhas", total)
