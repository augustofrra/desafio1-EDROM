
import numpy as np
import pandas as pd

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

RAIZ = Path(__file__).resolve().parent.parent

df = pd.read_csv(RAIZ / "dados" / "bola.csv")

# Utilizar apenas detecções com distância real disponível.
df = df[
    (df["deteccao"] == 1) &
    (df["distancia_real"].notna())
].copy()

df["h"] = df["y_max"] - df["y_min"]
df["w"] = df["x_max"] - df["x_min"]

df = df[(df["h"] > 0) & (df["w"] > 0)].copy()

y = df["distancia_real"].to_numpy()

# Modelos candidatos.
modelos = {
    "A - Inverso da altura":
        np.column_stack([1 / df["h"]]),

    "B - Polinomial inverso":
        np.column_stack([1 / df["h"], 1 / df["h"]**2]),

    "C - Altura + largura":
        np.column_stack([1 / df["h"], 1 / df["w"]])
}

resultados = []

# Validação: deixa um episódio inteiro de fora.
for nome, X in modelos.items():

    previsoes = np.zeros(len(df))
    erros_por_episodio = []

    for episodio in sorted(df["episodio"].unique()):

        treino = df["episodio"] != episodio
        teste = df["episodio"] == episodio

        modelo = LinearRegression()

        modelo.fit(
            X[treino],
            y[treino]
        )

        pred = modelo.predict(X[teste])

        previsoes[teste] = pred

        erro = mean_absolute_error(
            y[teste],
            pred
        )

        erros_por_episodio.append(erro)

    erro_geral = mean_absolute_error(
        y, previsoes
    )

    resultados.append({
        "modelo": nome,
        "MAE": erro_geral,
        "pior_episodio": max(erros_por_episodio)
    })

    print("\n", nome)
    print("Erro por episódio:", np.round(erros_por_episodio, 3))
    print("MAE geral:", round(erro_geral, 4))

tabela = pd.DataFrame(resultados)

tabela = tabela.sort_values("MAE")

print("\n========== CLASSIFICAÇÃO DOS MODELOS ==========")
print(tabela.to_string(index=False))

tabela.to_csv(
    RAIZ / "graficos" / "comparacao_modelos.csv",
    index=False
)