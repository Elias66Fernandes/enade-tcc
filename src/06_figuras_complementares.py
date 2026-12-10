"""Figuras complementares do TCC (Figuras 1, 2, 3, 4 e 6 do texto).
Uso: python -I 06_figuras_complementares.py <pasta_resultados>
Lê resultados/01_base.txt, 02_descritiva_icc.txt, tabela_composicao.csv e 04_modelos_curso.txt;
grava PNGs em resultados/figuras/. Rodar depois do 05_figuras_tabelas.py (que gera tabela_composicao.csv).
  Figura 1 (matrículas 2014 e 2024): dados externos do Censo da Educação Superior 2024 (INEP, 2025), não dos microdados do ENADE.
  Figura 2 (fluxograma): funil de 01_base.txt e totais da amostra de 02_descritiva_icc.txt e 04_modelos_curso.txt.
  Figura 3 (hierarquia): diagrama ilustrativo, sem dados.
  Figura 4 (perfil dos cursos): tabela_composicao.csv.
  Figura 6 (ponderações): 04_modelos_curso.txt (FGLS, peso n e peso igual)."""
import ast, re, sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

res = Path(sys.argv[1]); OUT = res / 'figuras'; OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'DejaVu Sans'], 'font.size': 11,
                     'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 300})
BLUE = '#1F5FA8'; ORANGE = '#D9731A'; GRID = '#DDDDDD'; DARK = '#222222'; MUT = '#555555'
BLUE_L = '#84A7CF'; ORANGE_L = '#EAB281'
br = lambda v, d=1: f'{v:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
inteiro = lambda v: f'{int(v):,}'.replace(',', '.')

# ---------- leitura dos resultados ----------
base = (res / '01_base.txt').read_text(encoding='utf-8')
funil = ast.literal_eval(re.search(r'Funil de filtros: (\{.*?\})', base).group(1))
m = re.search(r'Estudantes: (\d+) \| cursos: (\d+) \| IES: (\d+)', base); area_cursos, area_ies = int(m.group(2)), int(m.group(3))
m = re.search(r'estudantes=(\d+) cursos=(\d+) IES=(\d+)', (res / '02_descritiva_icc.txt').read_text(encoding='utf-8'))
n_est, n_cur, n_ies = map(int, m.groups())
txt04 = (res / '04_modelos_curso.txt').read_text(encoding='utf-8')
por_area = {a: tuple(map(int, re.search(rf'##### {a}: alunos=(\d+) cursos=(\d+)', txt04).groups())) for a in ['Engenharia', 'Saude']}
INSCRITOS_CURSOS, INSCRITOS_IES = 9812, 1347   # base inicial (Seção 3.2 do TCC)

# ---------- Figura: matrículas 2014 x 2024 ----------
ead24, pre24 = 5_189_391, 5_037_482
ead14, pre14 = ead24 / 3.867, pre24 / 0.777      # crescimento de 286,7% e queda de 22,3% (INEP, 2025)
fig, ax = plt.subplots(figsize=(7.2, 3.9))
x = np.array([0, 1]); w = 0.34
bp = ax.bar(x - w/2, [pre14/1e6, pre24/1e6], w, color=BLUE, label='Presencial')
be = ax.bar(x + w/2, [ead14/1e6, ead24/1e6], w, color=ORANGE, label='EaD')
for bars in (bp, be):
    for b in bars:
        ax.text(b.get_x() + b.get_width()/2, b.get_height() + 0.1, br(b.get_height(), 2), ha='center', va='bottom', fontsize=11)
ax.set_xticks(x, ['2014', '2024']); ax.set_ylim(0, 8)
ax.set_ylabel('Matrículas de graduação (milhões)')
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 0)))
ax.grid(axis='y', color=GRID); ax.set_axisbelow(True)
ax.set_ylim(0, 9)
ax.text(1.0, 8.3, 'Variação 2014-2024', ha='center', fontsize=10.5, color=DARK, fontweight='bold')
ax.text(1.0, 7.75, 'Presencial: −22,3%', ha='center', fontsize=10.5, color=BLUE, fontweight='bold')
ax.text(1.0, 7.2, 'EaD: +286,7% (50,7% do total em 2024)', ha='center', fontsize=10.5, color=ORANGE, fontweight='bold')
ax.legend(frameon=False, loc='upper left', ncol=2)
fig.tight_layout(); fig.savefig(OUT / f'fig_matriculas.png'); plt.close(fig)

# ---------- Figura: fluxograma da amostra ----------
fig, ax = plt.subplots(figsize=(7.2, 7.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 10.6); ax.axis('off')
def caixa(xc, yc, w, h, texto, fc='white', ec=DARK, bold=False, fs=10.5, color=DARK):
    ax.add_patch(FancyBboxPatch((xc - w/2, yc - h/2), w, h, boxstyle='round,pad=0.02,rounding_size=0.12', fc=fc, ec=ec, lw=1.1))
    ax.text(xc, yc, texto, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal', color=color, linespacing=1.35)
f = list(funil.values())
etapas = [('Inscritos no ENADE 2023', f[0], f'{inteiro(INSCRITOS_CURSOS)} cursos; {inteiro(INSCRITOS_IES)} IES'),
          ('Presentes com resultado válido', f[1], None),
          ('Participação válida na prova', f[2], None),
          ('Com nota geral (NT_GER)', f[3], None),
          ('Engenharia e Saúde', f[4], f'{inteiro(area_cursos)} cursos; {inteiro(area_ies)} IES')]
saidas = [f'Ausentes ou sem resultado válido: {inteiro(f[0] - f[1])}', f'Provas em branco: {inteiro(f[1] - f[2])}',
          f'Sem nota geral: {inteiro(f[2] - f[3])}', f'Outras áreas do ENADE: {inteiro(f[3] - f[4])}',
          f'Odontologia, Medicina e Eng. Florestal\n(sem cursos EaD): {inteiro(f[4] - n_est)}']
xm, wm, hm = 3.0, 5.0, 0.92
ys = [9.95, 8.25, 6.55, 4.85, 3.15]
for i, (t, n, sub) in enumerate(etapas):
    txt = f'{t}\n{inteiro(n)} estudantes' + (f'\n{sub}' if sub else '')
    caixa(xm, ys[i], wm, hm if not sub else 1.05, txt)
    ynext = ys[i + 1] if i + 1 < len(ys) else 1.15
    ytop_next = ynext + (0.53 if i + 1 < len(ys) and etapas[i + 1][2] else (0.47 if i + 1 < len(ys) else 0.75))
    ax.annotate('', xy=(xm, ytop_next), xytext=(xm, ys[i] - (0.53 if sub else 0.47)), arrowprops=dict(arrowstyle='-|>', color=DARK, lw=1.1))
    ymid = (ys[i] - (0.53 if sub else 0.47) + ytop_next) / 2
    ax.plot([xm, 6.15], [ymid, ymid], color=MUT, lw=0.9, ls=(0, (3, 2)))
    caixa(8.05, ymid, 3.8, 0.78 if '\n' in saidas[i] else 0.5, saidas[i], fc='#F3F3F3', ec='#AAAAAA', fs=9.5, color=MUT)
caixa(xm, 1.15, 5.6, 1.5, f'Amostra de análise\n{inteiro(n_est)} estudantes; {inteiro(n_cur)} cursos; {inteiro(n_ies)} IES\n'
      f'Engenharia: {inteiro(por_area["Engenharia"][0])} estudantes ({inteiro(por_area["Engenharia"][1])} cursos)\n'
      f'Saúde: {inteiro(por_area["Saude"][0])} estudantes ({inteiro(por_area["Saude"][1])} cursos)',
      fc='#E8EFF8', ec=BLUE, fs=10.5)
ax.text(xm, 1.71, ' ', fontsize=1)
fig.tight_layout(); fig.savefig(OUT / f'fig_fluxograma_amostra.png'); plt.close(fig)

# ---------- Figura: estrutura hierárquica ----------
fig, ax = plt.subplots(figsize=(7.2, 4.4)); ax.set_xlim(0, 13); ax.set_ylim(0, 7.0); ax.axis('off')
ies = [(2.75, 'IES A'), (7.65, 'IES B')]
cursos = [(1.05, 'P'), (2.75, 'E'), (4.45, 'P'), (6.8, 'P'), (8.5, 'E')]
pais = [0, 0, 0, 1, 1]
yI, yC, yE = 5.9, 3.75, 1.85
for xi, nome in ies:
    ax.add_patch(FancyBboxPatch((xi - 1.0, yI - 0.3), 2.0, 0.6, boxstyle='round,pad=0.02,rounding_size=0.1', fc='#EDEDED', ec=DARK, lw=1))
    ax.text(xi, yI, nome, ha='center', va='center', fontsize=10.5, fontweight='bold')
for k, (xc, m) in enumerate(cursos):
    xi = ies[pais[k]][0]
    ax.plot([xi, xc], [yI - 0.3, yC + 0.3], color=MUT, lw=0.9)
    fc = ORANGE_L if m == 'E' else BLUE_L; ec = ORANGE if m == 'E' else BLUE
    ax.add_patch(FancyBboxPatch((xc - 0.75, yC - 0.3), 1.5, 0.6, boxstyle='round,pad=0.02,rounding_size=0.1', fc=fc, ec=ec, lw=1.2))
    ax.text(xc, yC, 'EaD' if m == 'E' else 'Presencial', ha='center', va='center', fontsize=9.5)
    for s_ in range(-2, 3):
        xs = xc + s_ * 0.26
        ax.plot([xc, xs], [yC - 0.3, yE + 0.12], color='#BBBBBB', lw=0.7)
        ax.add_patch(plt.Circle((xs, yE), 0.11, fc='white', ec=ec, lw=1.1))
niveis = [(yI, 'Nível 3: instituição (IES)', 'categoria administrativa\norganização acadêmica'),
          (yC, 'Nível 2: curso', 'modalidade (EaD ou presencial)\ngrupo de curso e região\nindicadores de composição\nnota média e nº de estudantes'),
          (yE, 'Nível 1: estudante', 'nota geral (NT_GER)')]
ax.plot([9.75, 9.75], [1.2, 6.5], color=GRID, lw=1)
for y, t, d in niveis:
    ax.text(10.0, y + 0.2, t, fontsize=10, fontweight='bold', va='bottom')
    ax.text(10.0, y + 0.1, d, fontsize=8.8, color=MUT, va='top', linespacing=1.3)
ax.text(0.2, 0.55, 'Os arquivos dos microdados só se ligam pelo código do curso (CO_CURSO): o perfil do estudante não pode\n'
        'ser associado à sua nota e entra na análise apenas como indicador de composição do curso.', fontsize=9.2, color=DARK, va='center')
fig.tight_layout(); fig.savefig(OUT / f'fig_hierarquia.png'); plt.close(fig)

# ---------- Figura: perfil dos cursos ----------
ind = ['Trabalha 21 h\nou mais', 'Pai ou mãe com\nensino superior', 'Renda familiar\naté 1,5 SM', 'Sexo feminino']
tc = pd.read_csv(res / 'tabela_composicao.csv').set_index(['AREA', 'EAD'])
cols = ['P_TRAB_21H', 'P_PAIS_SUP', 'P_RENDA_ATE15SM', 'P_FEM']
dados = {nome: {'Presencial': list(tc.loc[(a, 0), cols] * 100), 'EaD': list(tc.loc[(a, 1), cols] * 100),
                'idade': (tc.loc[(a, 0), 'IDADE_MEDIA'], tc.loc[(a, 1), 'IDADE_MEDIA'])}
         for a, nome in [('Engenharia', 'Engenharia'), ('Saude', 'Saúde')]}
fig, axs = plt.subplots(1, 2, figsize=(7.2, 4.4), sharey=True)
y = np.arange(len(ind))[::-1]; h = 0.36
for ax, (area, d) in zip(axs, dados.items()):
    ax.barh(y + h/2, d['Presencial'], h, color=BLUE, label='Presencial')
    ax.barh(y - h/2, d['EaD'], h, color=ORANGE, label='EaD')
    for yy, v in zip(y + h/2, d['Presencial']): ax.text(v + 1.2, yy, br(v), va='center', fontsize=9)
    for yy, v in zip(y - h/2, d['EaD']): ax.text(v + 1.2, yy, br(v), va='center', fontsize=9)
    ax.set_xlim(0, 100); ax.set_xlabel('% (média entre cursos)')
    ax.set_title(area, fontsize=11, pad=22)
    ax.text(0.5, 1.02, f'idade média: {br(d["idade"][0])} (presencial) e {br(d["idade"][1])} (EaD) anos', transform=ax.transAxes, ha='center', va='bottom', fontsize=9, color=MUT)
    ax.grid(axis='x', color=GRID); ax.set_axisbelow(True)
axs[0].set_yticks(y, ind)
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_, l_, loc='lower center', ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(OUT / f'fig_perfil_cursos.png'); plt.close(fig)

# ---------- Figura: estimativas por esquema de ponderação ----------
specs = ['(i) Modalidade + grupo', '(ii) Todos os controles', '(iii) IES privadas', '(iv) Dentro da IES', '(v) Dentro da IES\n+ composição']
T = {}
for area, bloco in zip(['Engenharia', 'Saúde'], re.split(r'#####', txt04)[1:]):
    T[area] = {}
    for nome, rot in [('Interceptos aleatórios (principal)', r'FGLS \(int\. aleatorio\)'), ('Peso $n$ (estudantes)', r'peso n \(=OLS aluno\)'), ('Pesos iguais', r'peso igual')]:
        v = [float(x) for x in re.findall(rot + r'\s+beta_EaD=\s*(-?[\d.]+)', bloco)]
        assert len(v) == 5, (area, nome, len(v)); T[area][nome] = v
sty = {'Interceptos aleatórios (principal)': ('o', DARK, 0), 'Peso $n$ (estudantes)': ('s', ORANGE, -0.2), 'Pesos iguais': ('^', BLUE, 0.2)}
fig, axs = plt.subplots(1, 2, figsize=(7.2, 4.2), sharey=True)
yy = np.arange(len(specs))[::-1]
for ax, (area, d) in zip(axs, T.items()):
    ax.axvline(0, color=DARK, lw=1)
    for nome, vals in d.items():
        mk, c, off = sty[nome]
        ax.scatter(vals, yy + off, marker=mk, color=c, s=42, zorder=3, label=nome, edgecolor='white', linewidth=0.6)
    ax.set_xlim(-10, 1.5); ax.set_xticks([-10, -8, -6, -4, -2, 0]); ax.set_title(area, fontsize=11)
    ax.grid(axis='x', color=GRID); ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 0).replace('-', '−')))
    ax.set_xlabel('Diferença EaD - presencial (pontos)')
axs[0].set_yticks(yy, specs)
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_, l_, loc='lower center', ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(OUT / f'fig_ponderacao.png'); plt.close(fig)
print('Figuras complementares gravadas em', OUT)
