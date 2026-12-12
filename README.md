# EDROM Behaviour — Desafio 1: Interpretador da Bola

Repositório desenvolvido durante o processo seletivo da **EDROM — Equipe de Robótica Behaviour**.

Este projeto implementa, em Python, o interpretador do primeiro desafio: transformar as detecções visuais da bola em informações úteis para a navegação e a tomada de decisão de um robô de futebol.

## 1. Contexto

A cada quadro, o detector fornece uma caixa delimitadora (*bounding box*) da bola ou informa que não houve detecção. O interpretador utiliza esses dados para estimar:

- Se a bola está visível;
- Se está à esquerda, no centro ou à direita da imagem;
- Se está próxima do robô;
- Sua distância estimada, em metros, quando há uma detecção válida.

## 2. Cenário e dados

| Característica | Valor |
|---|---:|
| Resolução da câmera | 640 × 480 px |
| Abertura horizontal | 70° |
| Altura da câmera em relação ao chão | 0,45 m |
| Diâmetro da bola | 0,14 m |
| Frequência dos dados | 10 quadros/s |
| Episódios | 5 |

O conjunto utilizado está em `dados/bola.csv`. As colunas terminadas em `_real` são referências para avaliação e não são utilizadas pelo interpretador como entradas.

## 3. Solução implementada

A implementação está em `modelos/desafio1_bola.py`. A classe `InterpretadorBola` e o formato do dicionário de saída foram preservados.

### Visibilidade

O interpretador mantém o estado da bola por até 20 quadros sem detecção, evitando que uma falha pontual do detector provoque o desaparecimento imediato da bola.

### Lado

O centro horizontal da caixa é comparado com duas regiões da imagem:

- Esquerda: centro abaixo de 40% da largura;
- Centro: entre 40% e 60%;
- Direita: centro acima de 60%.

### Proximidade

A proximidade é classificada pela altura da caixa delimitadora. O limiar implementado é de 93 pixels.

### Distância

Foi selecionado um modelo polinomial inverso baseado na altura da caixa. Considerando `h = y_max - y_min`, a estimativa é:

\[
d = -0,389884 + \frac{93,092528}{h} - \frac{436,432511}{h^2}
\]

A distância é calculada quando há detecção e altura positiva; o resultado negativo é limitado a zero.

## 4. Comparação dos modelos

Foram comparadas três abordagens com validação por episódio, deixando um episódio inteiro fora do treinamento em cada rodada.

| Modelo | MAE médio |
|---|---:|
| Inverso da altura | 0,1727 m |
| Polinomial inverso | **0,1584 m** |
| Inverso da altura e da largura | 0,1748 m |

O modelo polinomial inverso apresentou o menor erro médio absoluto nessa comparação exploratória.

## 5. Resultados no avaliador

Última execução informada do avaliador:

| Métrica | Resultado |
|---|---:|
| Bola vista corretamente | 96,0% |
| Lado correto (bola visível) | 97,3% |
| Perto correto (bola visível) | 99,5% |
| Erro médio da distância | 0,15 m |
| Cobertura da estimativa | 95% dos quadros visíveis |

A análise por faixa de distância indicou maior dificuldade entre 3 e 4 metros, com erro médio observado de aproximadamente 0,345 m. Objetos distantes ocupam menos pixels; por isso, pequenas variações na caixa delimitadora podem causar variações relevantes na estimativa.

**Nota metodológica:** o MAE de 0,1584 m é o resultado da comparação por episódios. O resultado de 0,15 m é o informado pela execução do avaliador. Os coeficientes finais foram ajustados com os registros rotulados disponíveis; portanto, esse último resultado não deve ser interpretado como avaliação em um conjunto externo independente.

## 6. Análise do erro e limitações

Execute `python graficos/desafio1_grafico.py` na raiz do repositório. O script atualiza o gráfico `graficos/desafio1_erro_distancia.png` e gera duas tabelas de apoio:

- `desafio1_erro_por_faixa.csv`: quantidade de amostras, erro médio, mediano, máximo e viés por faixa de distância;
- `desafio1_resumo.csv`: cobertura da estimativa e métricas gerais.

A cobertura é calculada como a proporção de quadros em que o gabarito indica bola visível e o interpretador produziu uma distância válida. Ela é apresentada separadamente do erro: assim, quadros sem estimativa não desaparecem silenciosamente da análise. O gráfico usa apenas quadros com distância real e estimada válidas.

**Por que o erro tende a crescer com a distância?** A distância é inferida pelo tamanho aparente da bola. Quando ela está longe, sua caixa ocupa poucos pixels. Uma pequena variação da caixa causada pelo detector, arredondamento ou ruído representa uma fração maior do tamanho medido e pode alterar bastante a distância calculada.

**Onde a solução pode falhar:** caixas delimitadoras imprecisas, bola parcialmente ocluída, detecções espúrias, mudanças de iluminação, movimento da câmera/cabeça e diferenças de perspectiva ou calibração. O modelo pressupõe que a altura da caixa represente de forma consistente o tamanho aparente da bola. Falhas de detecção também reduzem a cobertura, mesmo quando não aparecem como erro no gráfico.

Na apresentação, use os números produzidos pelo script, não valores presumidos. A curva é descritiva do conjunto disponível e não garante generalização para dados reais ou não vistos. A quantidade limitada de episódios e o ajuste dos coeficientes com dados rotulados do próprio conjunto são limitações importantes.

## 7. Tecnologias

- Python
- NumPy
- Pandas
- Matplotlib
- Scikit-learn
- Git e GitHub

## 8. Como executar

### Pré-requisitos

- Python 3;
- Git.

### Clonar o repositório

```bash
git clone https://github.com/augustofrra/desafio1-EDROM.git
cd desafio1-EDROM
```

### Criar e ativar o ambiente virtual (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação de scripts, também é possível instalar e executar usando diretamente `.venv\Scripts\python.exe`.

### Instalar dependências

```bash
python -m pip install -r requirements.txt
```

### Executar o avaliador

```bash
python conferir.py 1
```

### Gerar o gráfico de erro

```bash
python graficos/desafio1_grafico.py
```

### Reproduzir a comparação dos modelos

```bash
python graficos/comparar_modelos.py
```

Os scripts de análise leem `dados/bola.csv`. O gráfico é salvo em `graficos/desafio1_erro_distancia.png` e a tabela comparativa em `graficos/comparacao_modelos.csv`.

## 9. Estrutura do repositório

```text
desafio1-EDROM/
├── dados/
│   └── bola.csv
├── modelos/
│   └── desafio1_bola.py
├── graficos/
│   ├── desafio1_grafico.py
│   ├── comparar_modelos.py
│   ├── desafio1_erro_distancia.png
│   └── comparacao_modelos.csv
├── conferir.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 10. Considerações finais

O desenvolvimento envolveu análise exploratória, comparação de modelos, validação por episódio e avaliação das limitações encontradas. O resultado é uma solução experimental para interpretar a posição e estimar a distância da bola a partir da caixa delimitadora fornecida pelo detector.

Os resultados são referentes ao conjunto disponibilizado e não garantem o mesmo desempenho em cenários reais ou em dados não observados.

---

**EDROM Behaviour — Processo Seletivo**  
**Desafio 1: Interpretador da Bola**
