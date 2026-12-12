
import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "modelos"))

from desafio1_bola import InterpretadorBola

df = pd.read_csv(RAIZ / "dados" / "bola.csv")

resultados = []

for episodio, grupo in df.groupby("episodio"):
    modelo = InterpretadorBola()

    for r in grupo.itertuples():
        saida = modelo.processar(
            r.t, r.deteccao,
            r.x_min, r.y_min,
            r.x_max, r.y_max
        )

        resultados.append({
            "episodio": episodio,
            "distancia_real": r.distancia_real,
            "distancia_estimada": saida["distancia_m"]
        })

res = pd.DataFrame(resultados)

res = res.dropna(
    subset=["distancia_real", "distancia_estimada"]
)

res["erro_absoluto"] = (
    res["distancia_estimada"] - res["distancia_real"]
).abs()

plt.figure(figsize=(10, 6))

plt.scatter(
    res["distancia_real"],
    res["erro_absoluto"],
    alpha=0.6
)

plt.xlabel("Distância real (m)")
plt.ylabel("Erro absoluto (m)")
plt.title("Erro da estimativa de distância - Desafio 1")
plt.grid(True)

plt.savefig(
    RAIZ / "graficos" / "desafio1_erro_distancia.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Registros avaliados:", len(res))
print("Erro médio:", round(res["erro_absoluto"].mean(), 3), "m")
print("Erro máximo:", round(res["erro_absoluto"].max(), 3), "m")

res["faixa"] = pd.cut(
    res["distancia_real"],
    bins=[0, 0.5, 1, 1.5, 2, 2.5, 3, 4]
)

print("\nERRO POR FAIXA DE DISTÂNCIA:")
print(
    res.groupby("faixa", observed=True)["erro_absoluto"]
    .agg(["count", "mean", "median", "max"])
    .round(3)
)

res["faixa"] = pd.cut(
    res["distancia_real"],
    bins=[0, 0.5, 1, 1.5, 2, 2.5, 3, 4]
)

print("\nERRO POR FAIXA DE DISTÂNCIA:")
print(
    res.groupby("faixa", observed=True)["erro_absoluto"]
    .agg(["count", "mean", "median", "max"])
    .round(3)
)