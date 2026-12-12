# EDROM Behaviour — Desafio 1: Interpretador da Bola

Repositório desenvolvido durante o processo seletivo da **EDROM — Equipe de Robótica Behaviour**.

Este projeto apresenta a implementação de uma solução em Python para o primeiro desafio técnico: interpretar as informações fornecidas pelo detector de bola de um robô de futebol, transformando detecções visuais em informações úteis para sua navegação e tomada de decisão.

## 1. Contexto

O detector de bola fornece, a cada quadro da câmera, uma caixa delimitadora (*bounding box*) indicando a posição do objeto na imagem ou informa que nenhuma detecção foi realizada.

Entretanto, para que o robô possa tomar decisões, é necessário interpretar essas informações e determinar:

- Se a bola está visível;
- Em qual lado da imagem ela se encontra;
- Se está próxima do robô;
- Qual é sua distância estimada, em metros.

O objetivo deste desafio é desenvolver um interpretador capaz de realizar essa tradução.

## 2. Características do cenário

O conjunto de dados apresenta os seguintes parâmetros:

| Característica | Valor |
|---|---:|
| Resolução da câmera | 640 × 480 px |
| Abertura horizontal | 70° |
| Altura da câmera em relação ao chão | 0,45 m |
| Diâmetro da bola | 0,14 m |
| Frequência dos dados | 10 quadros/s |
| Episódios disponíveis | 5 |

Os dados estão organizados em `dados/bola.csv`.

As colunas terminadas em `_real` representam os valores de referência utilizados exclusivamente para avaliação da solução.

## 3. Solução implementada

A implementação está localizada em:

`modelos/desafio1_bola.py`

A solução preserva a classe `InterpretadorBola` e o formato de saída exigido pelo avaliador oficial.

### 3.1 Identificação da bola

O sistema utiliza as informações da detecção e mantém o estado de visibilidade da bola, considerando possíveis falhas temporárias do detector.

### 3.2 Identificação do lado

A posição horizontal da bola é estimada pelo centro da caixa delimitadora.

A imagem é dividida em três regiões:

- Esquerda;
- Centro;
- Direita.

### 3.3 Classificação de proximidade

A proximidade é determinada a partir das dimensões da caixa delimitadora, utilizando um limiar experimental.

### 3.4 Estimativa de distância

Após comparar diferentes abordagens, foi escolhido um modelo de regressão polinomial inversa baseado na altura da caixa delimitadora.

Considerando:

\[
h = y_{max} - y_{min}
\]

A distância é estimada por:

\[
d = -0,389884 + \frac{93,092528}{h} - \frac{436,432511}{h^2}
\]

O modelo foi selecionado por apresentar o menor erro médio absoluto entre as três alternativas avaliadas na comparação experimental.

## 4. Comparação dos modelos

Foram avaliadas três abordagens para estimar a distância:

| Modelo | Erro médio absoluto |
|---|---:|
| Inverso da altura | 0,1727 m |
| Polinomial inverso | **0,1584 m** |
| Altura + largura | 0,1748 m |

A comparação foi realizada utilizando validação por episódio, deixando um episódio de fora em cada rodada.

O modelo polinomial inverso apresentou o melhor resultado médio.

## 5. Resultados obtidos

Na última execução do avaliador oficial, foram obtidos os seguintes resultados:

| Métrica | Resultado |
|---|---:|
| Bola vista corretamente | 96,0% |
| Lado correto (bola visível) | 97,3% |
| Perto correto (bola visível) | 99,5% |
| Erro médio da distância | 0,15 m |
| Cobertura da estimativa | 95% dos quadros visíveis |

### Análise dos erros

A análise dos gráficos mostrou que a precisão da estimativa varia conforme a distância da bola.

Objetos mais distantes ocupam menos pixels na imagem. Consequentemente, pequenas variações na caixa delimitadora podem provocar alterações significativas na distância estimada.

Na faixa entre 3 e 4 metros, por exemplo, o erro médio observado foi de aproximadamente 0,345 m na análise anterior do modelo.

Essa característica representa uma das principais limitações identificadas na solução.

## 6. Tecnologias utilizadas

- Python
- Pandas
- NumPy
- Matplotlib
- Scikit-learn
- Git e GitHub

## 7. Como executar

### Pré-requisitos

- Python 3 instalado;
- Git instalado.

### Clonar o repositório

```bash
git clone https://github.com/augustofrra/desafio1-EDROM.git
cd desafio1-EDROM
```

### Criar ambiente virtual

No Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Instalar dependências

```bash
python -m pip install -r requirements.txt
```

### Executar o avaliador oficial

```bash
python conferir.py 1
```

### Gerar o gráfico de erros

```bash
python graficos/desafio1_grafico.py
```

### Comparar os modelos

```bash
python graficos/comparar_modelos.py
```

Os gráficos e resultados gerados são armazenados na pasta `graficos/`.

## 8. Estrutura do projeto

```text
desafio1-EDROM/
│
├── dados/
│   └── bola.csv
│
├── modelos/
│   └── desafio1_bola.py
│
├── graficos/
│   ├── desafio1_grafico.py
│   ├── comparar_modelos.py
│   └── [gráficos e resultados]
│
├── conferir.py
├── requirements.txt
└── README.md
```

## 9. Considerações finais

O desenvolvimento desta solução envolveu análise exploratória dos dados, experimentação com diferentes modelos, comparação de resultados e avaliação das limitações encontradas.

Mais do que alcançar bons indicadores no conjunto disponibilizado, o objetivo foi compreender como as informações visuais podem ser transformadas em estimativas úteis para o comportamento de um robô.

Os resultados apresentados são experimentais e não garantem o mesmo desempenho em situações reais ou em conjuntos de dados não observados.

---

**EDROM Behaviour | Processo Seletivo**

Desafio 1 — Interpretador da Bola
