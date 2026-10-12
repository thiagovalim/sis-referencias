# sis-referencias

Fonte versionada das **tabelas de referência** do Sis — os dados de LEI que o ERP importa: CFOP, CEST,
municípios do IBGE, alíquotas IBPT e a tabela CST × cClassTrib do IBS/CBS.

O ERP lê o `manifest.json` da raiz deste repositório (`Referencias:FonteUrl`, default
`https://raw.githubusercontent.com/thiagovalim/sis-referencias/main`), baixa cada arquivo declarado,
**confere o SHA-256** e importa. Quem manda sincronizar é o `sisPainel` (comando §7.13 do canal de
provisionamento); no SaaS o cliente não atualiza referência pela tela.

> ⚠️ O repositório precisa ser **público**: o atualizador do ERP baixa por HTTPS sem autenticação.
> Repositório privado devolve 404 no `raw.githubusercontent.com` e a atualização falha dizendo que não
> encontrou o manifesto.

## Layout dos arquivos — é CONTRATO

Os parsers do ERP (`src/Application/Sis.Application/ReferenceContext/Import/`) esperam exatamente estes
formatos, herdados do importador legado. **Mudar um arquivo sem mudar o parser quebra a importação em
silêncio** — o registro é descartado com aviso, e a tabela fica pela metade.

| `tipo` | Arquivo | Formato |
|---|---|---|
| `Municipality` | `dados/municipios.txt` | txt `\|`, **ISO-8859-1**, com cabeçalho. `[0]` código IBGE de 7 dígitos · `[1]` nome. A UF **não** vem no arquivo — sai dos 2 primeiros dígitos do código. |
| `Cfop` | `dados/cfop.csv` | csv `;`, UTF-8, com cabeçalho, 6 colunas. `[0]` código com pontos (`1.101`) · `[1]` descrição · `[2..5]` flags `1`/`0` de NF-e, comunicação, transporte, devolução. |
| `Cest` | `dados/cest.csv` | csv `;`, UTF-8, com cabeçalho, 6 colunas. `[0]` CEST com pontos (7 dígitos) · `[1]` NCM (vários no mesmo campo geram um registro por par CEST×NCM) · `[4]` descrição. |
| `Ibpt` | `dados/ibpt.zip` | zip com um csv por UF, `TabelaIBPTax<UF>*.csv`, **ISO-8859-1**, `;`, 13 colunas. **A UF vem do NOME do arquivo**, não do conteúdo. Além das alíquotas, é a única fonte que semeia NCM, NBS e LC 116. |
| `CstIbsCbs` | `dados/ibscbs.csv` | csv `;`, UTF-8, com cabeçalho, ≥17 colunas, campos **entre aspas com `;` e quebras de linha internas**. `[0]` CST · `[2]` cClassTrib · `[8]`/`[9]` pRed IBS/CBS · `[11]` tributação regular · `[13]` monofásica · `[16]` diferimento. |
| `PayrollInss` | `dados/folha-inss.csv` | csv `;`, UTF-8, com cabeçalho, 4 colunas: `vigencia` (`yyyy-MM-dd`) · `faixa` (1..N) · `limite` · `aliquota`. Números com **ponto** decimal. ⚠️ **Retrato COMPLETO de todas as vigências** — a importação substitui a tabela inteira; vigência nova = acrescentar linhas, nunca trocar as antigas. |
| `PayrollIrrf` | `dados/folha-irrf.csv` | csv `;`, UTF-8, com cabeçalho, 5 colunas: `vigencia` · `faixa` · `limite` (**vazio = faixa final**) · `aliquota` · `deducao`. Mesma regra do retrato completo. 🔴 A reforma do IR de **2026** (redutor) NÃO é expressável aqui — exige regra nova no motor do ERP antes de a vigência entrar. |
| `PayrollParameters` | `dados/folha-parametros.csv` | csv `;`, UTF-8, com cabeçalho, 8 colunas: `vigencia` · `salario_minimo` · `teto_inss` · `fgts` · `deducao_dependente` · `desconto_simplificado` · `limite_salario_familia` · `cota_salario_familia`. Uma linha por vigência; retrato completo. |
| `RfbChartAccount` | `dados/plano-referencial-rfb.csv` | csv `;`, UTF-8 (com BOM), com cabeçalho, 10 colunas, campos **entre aspas com `;` e quebras de linha internas** (as orientações). `[0]` plano (o `COD_PLAN_REF` da ECD, 1–10) · `[1]` código publicado · `[2]` descrição · `[3]` início da vigência (`ddMMyyyy`) · `[4]` fim (vazio = vigente) · `[5]` tipo `S`/`A` · `[6]` conta superior · `[7]` nível · `[8]` natureza (o `COD_NAT`: 1 ativo, 2 passivo, 3 PL, 4 resultado, 5 compensação, 9 outras) · `[9]` orientações da RFB. **Retrato COMPLETO dos dez planos** — a importação substitui a tabela inteira. Gerado por `scripts/gerar-plano-referencial-rfb.py` (ver *Origem dos dados*). |

O `tipo` é o nome do membro de `ReferenceKind` no ERP. ⛔ Tipo desconhecido é **ignorado sem erro** — o
arquivo simplesmente não é importado.

Existe ainda o tipo `Xsd` (pacote de schemas DF-e já achatado), que não alimenta tabela: é aplicado no
diretório de schemas. Ele não está publicado aqui ainda.

## Como atualizar uma tabela

```bash
# 1. substitua o arquivo em dados/
cp ~/Downloads/cfop.csv dados/cfop.csv

# 2. recalcule o manifesto (sem isso o ERP recusa por SHA-256 divergente)
bash scripts/gerar-manifest.sh

# 3. commite e empurre
git add -A && git commit -m "cfop: tabela de <data>" && git push
```

Depois, no `sisPainel`, mande **atualizar as referências**. A importação **substitui a tabela inteira**
(CFOP, CEST, municípios, IBPT e CST IBS/CBS); NCM, NBS e LC 116 são **semeadas** — só entra o que falta,
para não descartar descrição melhor vinda de outra fonte.

## Origem dos dados

**Plano de Contas Referencial da RFB** (`dados/plano-referencial-rfb.csv`, 2026-10-12): gerado por
`scripts/gerar-plano-referencial-rfb.py` a partir da planilha oficial *Tabelas Dinâmicas e Planos de Contas
Referenciais* publicada com o leiaute 12 da ECF (gov.br/sped › ECF › Manuais e documentos técnicos,
`tabelas_dinamicas_ecf_leiaute_12_28_05_2026_ac_2025_sit_esp_2026.xlsx`). O Manual da ECD (leiaute 9,
§1.17) manda usar exatamente os planos da ECF; o mapa `COD_PLAN_REF` → abas está no script. Para atualizar:
baixe a planilha nova, rode `python3 -I scripts/gerar-plano-referencial-rfb.py <xlsx> dados/plano-referencial-rfb.csv <pasta-com-openpyxl>`
e regere o manifesto.

Os arquivos vieram de `https://downloads.softconn.com.br/` (`cfop.csv`, `cest.csv`, `municipios.txt`,
`ibpt.zip`, `ibscbs.csv`), que era a fonte do importador do sistema legado. A carga inicial deste
repositório é cópia byte a byte dela.
