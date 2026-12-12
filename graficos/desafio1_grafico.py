"""Análise reproduzível do erro de distância — Desafio 1."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "modelos"))
from desafio1_bola import InterpretadorBola

out = ROOT / "graficos"
out.mkdir(exist_ok=True)
df = pd.read_csv(ROOT / "dados" / "bola.csv")
rows = []
for episodio, grupo in df.groupby("episodio", sort=False):
    modelo = InterpretadorBola()
    for r in grupo.itertuples():
        s = modelo.processar(r.t, r.deteccao, r.x_min, r.y_min, r.x_max, r.y_max)
        rows.append({"episodio": episodio, "distancia_real": r.distancia_real,
                     "distancia_estimada": s["distancia_m"],
                     "bola_vista_real": r.bola_vista_real})

res = pd.DataFrame(rows)
for c in ("distancia_real", "distancia_estimada", "bola_vista_real"):
    res[c] = pd.to_numeric(res[c], errors="coerce")
visiveis = res.bola_vista_real.eq(1)
validos_mask = visiveis & res.distancia_real.notna() & res.distancia_estimada.notna()
validos = res.loc[validos_mask].copy()
total_visiveis, total_estimadas = int(visiveis.sum()), int(validos_mask.sum())
cobertura = total_estimadas / total_visiveis if total_visiveis else np.nan
validos["erro_assinado"] = validos.distancia_estimada - validos.distancia_real
validos["erro_absoluto"] = validos.erro_assinado.abs()

bins = [-np.inf, .5, 1, 1.5, 2, 2.5, 3, 4, np.inf]
labels = ["<=0,5", "0,5–1", "1–1,5", "1,5–2", "2–2,5", "2,5–3", "3–4", ">4"]
validos["faixa"] = pd.cut(validos.distancia_real, bins=bins, labels=labels)
faixas = validos.groupby("faixa", observed=False).agg(
    amostras=("erro_absoluto", "size"),
    erro_medio=("erro_absoluto", "mean"),
    erro_mediano=("erro_absoluto", "median"),
    erro_maximo=("erro_absoluto", "max"),
    vies_medio=("erro_assinado", "mean")
).reindex(labels)
faixas.to_csv(out / "desafio1_erro_por_faixa.csv", sep=";", decimal=",")

fig, ax = plt.subplots(figsize=(10, 6))
ax.scatter(validos.distancia_real, validos.erro_absoluto, alpha=.55, s=22, label="Quadros")
centros = [.25, .75, 1.25, 1.75, 2.25, 2.75, 3.5, 4.5]
ax.plot(centros, faixas.erro_medio.values, marker="o", linewidth=2,
        label="Erro absoluto médio por faixa")
ax.set(xlabel="Distância real (m)", ylabel="Erro absoluto da distância (m)",
       title="Erro da estimativa em função da distância real")
ax.grid(True, alpha=.3)
ax.legend()
fig.tight_layout()
fig.savefig(out / "desafio1_erro_distancia.png", dpi=300)
plt.close(fig)

pd.DataFrame([{
    "quadros_totais": len(res), "quadros_visiveis_reais": total_visiveis,
    "quadros_com_estimativa": total_estimadas, "cobertura": cobertura,
    "erro_absoluto_medio_m": validos.erro_absoluto.mean(),
    "erro_absoluto_mediano_m": validos.erro_absoluto.median(),
    "erro_absoluto_maximo_m": validos.erro_absoluto.max(),
    "vies_medio_m": validos.erro_assinado.mean()
}]).to_csv(out / "desafio1_resumo.csv", index=False)

print(f"Quadros totais: {len(res)}")
print(f"Quadros visíveis no gabarito: {total_visiveis}")
print(f"Quadros com estimativa: {total_estimadas}")
print(f"Cobertura: {cobertura:.1%}" if total_visiveis else "Cobertura indisponível")
if not validos.empty:
    print(f"MAE: {validos.erro_absoluto.mean():.3f} m")
    print(f"Erro mediano: {validos.erro_absoluto.median():.3f} m")
    print(f"Erro máximo: {validos.erro_absoluto.max():.3f} m")
    print(f"Viés (estimada - real): {validos.erro_assinado.mean():+.3f} m")
print("\nErro por faixa:")
print(faixas.round(3).to_string())
print("\nGráficos e tabelas atualizados na pasta graficos/.")
