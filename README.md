# Desempenho no ENADE 2023: presencial × EaD (Engenharia e Saúde)

Código do TCC *Análise Comparativa do Desempenho Acadêmico entre Modalidades de Ensino em Cursos de
Graduação: um estudo com dados do ENADE nas áreas de Engenharia e Saúde* (UFMA, Engenharia da Computação).

Os microdados do INEP são agrupados e só podem ser ligados pelo código do curso (`CO_CURSO`). Por isso a modalidade
é estimada **no nível do curso** (estudante → curso → IES), e as características dos estudantes entram como
indicadores de composição do curso. Detalhes e limitações estão no Capítulo 3 do trabalho.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `src/00_extrai_dados.py` | extrai do zip oficial os arquivos usados (`microdados2023_arq*.txt`) para `data/raw/` |
| `src/01_prepara_base.py` | filtros de elegibilidade, classificação das áreas, indicadores de composição → `estudantes.csv`, `cursos.csv` |
| `src/02_descritiva_icc.py` | estatística descritiva (amostra de análise e ampliada, rotuladas), ICC e efeito de delineamento |
| `src/04_modelos_curso.py` | **modelo principal** (nível do curso, pesos de intercepto aleatório, EP robustos por IES) e robustez; opcional `min_alunos` |
| `src/03_modelos.py` | modelo misto de dois níveis (REML) e regressões de comparação (requer `statsmodels`) |
| `src/05_figuras_tabelas.py` | boxplot e gráfico de floresta (Figuras 5 e 7) e tabela de composição |
| `src/06_figuras_complementares.py` | Figuras 1, 2, 3, 4 e 6 (matrículas, fluxograma, hierarquia, perfil dos cursos, ponderações) |
| `resultados/` | criada ao rodar o pipeline (`*.txt`, `cursos.csv`, `tabela_composicao.csv`, `figuras/`); **não é versionada** |

## Como reproduzir

1. Baixe o zip dos microdados do ENADE 2023 no portal de dados abertos do INEP
   (<https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enade>). Os dados **não** estão neste repositório.
2. Python 3.10 ou superior:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
   pip install -r requirements.txt
   python src/00_extrai_dados.py caminho/para/microdados_enade_2023.zip
   python run_all.py
   ```
3. As saídas aparecem em `resultados/`, que é gerada localmente e não é versionada (inclui `estudantes.csv`, com cerca de 50 MB).

A execução completa do passo 01 lê o arquivo de notas (~90 MB) e pode levar alguns minutos.
Se já tiver `resultados/cursos.csv` e `estudantes.csv`, é possível rodar só uma etapa, por exemplo
`python -I src/04_modelos_curso.py resultados` (modelo principal) ou `python -I src/04_modelos_curso.py resultados 10` (cursos com ≥ 10 estudantes).

## Decisões de classificação (conferir em `src/01_prepara_base.py`)

- Presença válida: `TP_PRES = 555` e `TP_PR_GER = 555`, com `NT_GER` não nulo.
- Modalidade: `CO_MODALIDADE` 0 = EaD, 1 = presencial.
- Privada: `CO_CATEGAD` ∈ {4, 5, 8}.
- Engenharia: grupos 5710, 5806, 5814, 5902, 6002, 6008, 6208, 6307, 6405, 6411. Saúde: 6, 12, 19, 23, 27, 28, 36, 55.
  A comparação entre modalidades usa apenas os grupos com cursos nas duas modalidades.
- Indicadores de composição calculados por curso, com todos os inscritos que responderam o questionário.

## Amostras usadas

- **Amostra de análise** (`AREA_COMPARAVEL == 1`): grupos de curso com oferta nas duas modalidades; 217.985 estudantes,
  6.506 cursos e 1.165 IES. É a base de todas as tabelas e figuras do Capítulo 4 e de todos os modelos.
- **Amostra ampliada**: todos os estudantes de Engenharia e Saúde (273.771), incluindo grupos sem EaD (Medicina,
  Odontologia, Engenharia Florestal). Aparece só no funil de seleção (`01_base.txt`) e, rotulada como tal, no fim da
  descritiva do `02_descritiva_icc.txt`.

## Onde está cada resultado do texto

Depois de rodar `run_all.py`, cada tabela e figura do texto pode ser conferida assim:

| Texto do TCC | Arquivo em `resultados/` | Rótulo no arquivo |
|---|---|---|
| Tabela 1 (amostra) | `02_descritiva_icc.txt` | `[AMOSTRA DE ANALISE] Categoria administrativa` |
| Tabela 2 (composição) | `tabela_composicao.csv` | - |
| Tabela 3 (nota geral) | `02_descritiva_icc.txt` | `[AMOSTRA DE ANALISE ...] Descritiva (estudante)` |
| Seção 4.3 (ICC e DEFF) | `02_descritiva_icc.txt` | `ICC (modelo nulo, REML)` e `ICC(1) por ANOVA` |
| Tabelas 4 e 5 (modelo principal) | `04_modelos_curso.txt` | linhas `(i)` a `(v)`, estimador `FGLS (int. aleatorio)` |
| Tabela 6 (ponderações) | `04_modelos_curso.txt` | `FGLS` = Interc.; `peso n` = Peso n; `peso igual` = Igual |
| Tabela 7 (cursos com 10 ou mais estudantes) | `04_modelos_curso_min10.txt` | linhas `(i)` a `(v)`, `FGLS` |
| Tabela 8 (modelo misto) | `03_modelos.txt` | `(i) misto`, `(ii) misto`, `(iii) misto` |
| Tabela 9 (sem ajuste) | `03_modelos.txt` e `04_modelos_curso.txt` | `[ingenuo ...]`, `[curso, bruto]`, `OLS cluster ... MQO aluno` |
| Figura 1 (matrículas 2014 e 2024) | `figuras/fig_matriculas.png` | `06_figuras_complementares.py`; dados do Censo da Educação Superior 2024 (INEP), não dos microdados |
| Figura 2 (seleção da amostra) | `figuras/fig_fluxograma_amostra.png` | `06_figuras_complementares.py`, a partir de `01_base.txt` |
| Figura 3 (estrutura hierárquica) | `figuras/fig_hierarquia.png` | `06_figuras_complementares.py` (diagrama ilustrativo) |
| Figura 4 (perfil dos cursos) | `figuras/fig_perfil_cursos.png` | `06_figuras_complementares.py`, a partir de `tabela_composicao.csv` |
| Figura 5 (boxplot das médias dos cursos) | `figuras/fig_boxplot_cursos.png` | `05_figuras_tabelas.py` |
| Figura 6 (ponderações) | `figuras/fig_ponderacao.png` | `06_figuras_complementares.py`, a partir de `04_modelos_curso.txt` |
| Figura 7 (modelo principal) | `figuras/fig_forest_modelo.png` | `05_figuras_tabelas.py` |

Exemplo: a diferença EaD - presencial com todos os controles, linha `(ii)` de `04_modelos_curso.txt`, é 0,02 ponto
em Engenharia e -0,92 ponto em Saúde, como nas Tabelas 4 e 5.

## Licença e dados

Código sob licença MIT (`LICENSE`). Os microdados pertencem ao INEP e devem ser obtidos na fonte oficial.
