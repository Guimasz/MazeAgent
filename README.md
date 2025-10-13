# 🤖 MazeAgent

Agente inteligente para navegação autônoma em labirintos desenvolvido para a disciplina de Inteligência Artificial na UCSAL.

## 🚀 Como executar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 record_run.py  # 🎥 gera o vídeo run.mp4
# ou
python3 main.py        # 🖥️ mostra a execução no terminal
```

💡 **Nota**: para usar um labirinto diferente, basta substituir o arquivo `maze.txt` na raiz do projeto ou alterar a constante `MAZE_PATH` em `main.py` para apontar para outro ficheiro.

## 📋 Requisitos resumidos

- **Entrada**: arquivo `.txt` (ex.: `maze.txt`) com os símbolos:
  - `X` 🧱 (parede)
  - `_` ⬜ (caminho)
  - `o` 🍎 (comida)
  - `E` 🚪 (entrada)
  - `S` 🏁 (saída)
  
- **Estrutura** em duas classes principais:
  - `Enviroment` 🗺️: carrega o mapa, fornece o sensor 3x3, valida movimentos e remove comida coletada.
  - `Agent` 🤖: guarda posição, memória parcial do labirinto, heurísticas de decisão e placar.
  
- **Objetivo** 🎯: coletar todas as comidas visíveis no mapa e alcançar a saída.

- **Pontuação** 📊: `+10` por comida, `-1` por passo. O total aparece no console e também no vídeo.

- **Entrega** 📦: código, execução interativa no terminal e vídeo (`run.mp4`) gerado com OpenCV.

## 🧠 Lógica de tomada de decisão do agente

1. **Sensoriamento** 👁️: a cada passo o agente recebe uma matriz 3x3 com o entorno imediato e atualiza sua memória parcial do labirinto.

2. **Heurística principal** 🎲:
   - ✅ Procura comida adjacente e se move para ela imediatamente.
   - 📐 Se houver comida nas diagonais e mais de um caminho livre, escolhe a direção que minimiza a distância Manhattan até uma dessas comidas.
   - 🔍 Caso não exista comida visível, prioriza células ainda não visitadas, usando uma pontuação heurística para favorecer regiões pouco exploradas.
   - ⚖️ Persistindo empate, prefere células com menor número de visitas e evita voltar ao passo anterior sem necessidade.

3. **Plano final** 🗺️➡️🏁: assim que todo alimento é coletado, o agente roda um BFS sobre sua memória para encontrar o caminho conhecido mais curto até a saída e executa essa trilha passo a passo.

## 📁 Estrutura básica dos arquivos

- 📄 `main.py`: laço principal de execução no terminal.
- 🤖 `agent.py`: implementação da inteligência do agente.
- 🗺️ `enviroment.py`: leitura do mapa e interface de sensores/atuadores.
- 🎨 `video_utils.py`: renderização quadro a quadro usando apenas OpenCV.
- 🎬 `record_run.py`: script que usa as utilidades de vídeo para gerar `run.mp4`.
- 📚 `docs/REQUIREMENTS.md`: requisitos completos do trabalho.

## 🎨 Features Visuais

O vídeo gerado inclui:
- 🍎 Maçãs vermelhas realistas com folha e brilho
- 🤖 Robô animado com olhos expressivos e seta direcional
- 📊 HUD profissional com barra de progresso
- 🎯 Indicadores de células visitadas
- 🏗️ Texturas modernas (tijolos, portas, bandeiras)

## 🛠️ Tecnologias

- 🐍 Python 3
- 📹 OpenCV (cv2)
- 🔢 NumPy
- 🧮 Algoritmos de Busca (BFS)
- 🎮 Sistemas de Decisão Heurística
