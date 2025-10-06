import cv2
import numpy as np

# Mapeamento de cores BGR para cada tipo de célula
COLOR_MAP = {
    'X': (12, 12, 12),      # parede - preto levemente iluminado
    '_': (255, 255, 255),   # caminho - branco vivo
    'o': (180, 250, 200),   # comida - fundo verde-claro vibrante
    'E': (40, 180, 255),    # entrada - laranja/azul forte
    'S': (200, 80, 255),    # saída - roxo intenso
}


def maze_to_frame(maze, agent, cell_size=32, draw_grid=False):
    """Converte o estado atual do labirinto + agente em um frame (BGR numpy array).

    Params
    ------
    maze : list[list[str]]
        Matrizes de caracteres do ambiente (cada linha é lista de chars).
    agent : objeto
        Deve expor `position` (x,y), `steps`, `food_collected` e `total_food`.
    cell_size : int
        Tamanho (em pixels) de cada célula quadrada.
    draw_grid : bool
        Se True, desenha linhas de grade entre células.
    """

    h = len(maze)
    w = max(len(r) for r in maze) if h > 0 else 0

    img_h = h * cell_size
    img_w = w * cell_size
    frame = np.zeros((img_h, img_w, 3), dtype=np.uint8)

    # preencher células e desenhar ícones que lembram emojis usando primitives do OpenCV
    for y, row in enumerate(maze):
        for x, ch in enumerate(row):
            x0 = x * cell_size
            y0 = y * cell_size
            # fundo da célula
            bg = COLOR_MAP.get(ch, (160, 160, 160))
            cv2.rectangle(frame, (x0, y0), (x0 + cell_size - 1, y0 + cell_size - 1), bg, -1)

            # desenhar 'emoji' simplificado por tipo de célula
            cx = x0 + cell_size // 2
            cy = y0 + cell_size // 2
            r = max(3, int(cell_size * 0.28))

            if ch == 'o':
                # maçã: círculo vermelho com folha verde brilhante
                cv2.circle(frame, (cx, cy), r, (40, 40, 230), -1)
                # folha
                cv2.ellipse(frame, (cx + int(r * 0.55), cy - int(r * 0.75)), (int(r * 0.55), int(r * 0.38)), 25, 0, 360, (70, 200, 90), -1)
                # brilho
                cv2.circle(frame, (cx - int(r * 0.35), cy - int(r * 0.35)), max(1, r // 6), (250, 250, 250), -1)

            elif ch == 'E':
                # porta: retângulo com contorno
                door_w = int(cell_size * 0.5)
                door_h = int(cell_size * 0.75)
                x1 = cx - door_w // 2
                y1 = cy - door_h // 2
                x2 = x1 + door_w
                y2 = y1 + door_h
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 140, 255), -1)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 80, 200), 2)
                # maçaneta
                cv2.circle(frame, (x2 - max(2, door_w // 8), cy), max(1, door_w // 12), (40, 220, 255), -1)

            elif ch == 'S':
                # bandeira de chegada: haste + triângulo
                pole_h = int(cell_size * 0.7)
                pole_x = cx - int(cell_size * 0.3)
                pole_y1 = cy - pole_h // 2
                pole_y2 = pole_y1 + pole_h
                cv2.line(frame, (pole_x, pole_y1), (pole_x, pole_y2), (90, 90, 90), max(1, cell_size // 12))
                # bandeira vermelha (triângulo)
                pts = np.array([
                    (pole_x + 1, pole_y1 + int(cell_size * 0.05)),
                    (pole_x + int(cell_size * 0.45), pole_y1 + int(cell_size * 0.18)),
                    (pole_x + 1, pole_y1 + int(cell_size * 0.35))
                ], np.int32)
                cv2.fillPoly(frame, [pts], (40, 40, 255))

            elif ch == 'X':
                # parede: desenhar textura simples (linhas diagonais)
                for i in range(0, cell_size, max(4, cell_size // 8)):
                    cv2.line(frame, (x0 + i, y0), (x0, y0 + i), (60, 60, 60), 1)
            else:
                # caminho e outros: opcionalmente desenhar pequeno brilho
                if ch == '_':
                    cv2.circle(frame, (cx, cy), max(1, r // 4), (240, 240, 240), -1)

    # grade (opcional)
    if draw_grid:
        line_color = (200, 200, 200)
        for xi in range(w + 1):
            cv2.line(frame, (xi * cell_size, 0), (xi * cell_size, img_h), line_color, 1)
        for yi in range(h + 1):
            cv2.line(frame, (0, yi * cell_size), (img_w, yi * cell_size), line_color, 1)

    # agente (desenho similar a um 'emoji' de robô)
    if getattr(agent, 'position', None) is not None:
        ax, ay = agent.position
        cx = int(ax * cell_size + cell_size / 2)
        cy = int(ay * cell_size + cell_size / 2)
        radius = max(2, int(cell_size * 0.35))
        # corpo do robô
        cv2.rectangle(frame, (cx - radius, cy - radius), (cx + radius, cy + radius), (235, 235, 235), -1)
        # olhos
        eye_y = cy - max(1, radius // 3)
        eye_dx = max(1, radius // 2)
        cv2.circle(frame, (cx - eye_dx, eye_y), max(1, radius // 5), (30, 30, 30), -1)
        cv2.circle(frame, (cx + eye_dx, eye_y), max(1, radius // 5), (30, 30, 30), -1)
        # antena
        cv2.line(frame, (cx, cy - radius), (cx, cy - radius - max(2, radius // 2)), (80, 80, 80), 2)
        cv2.circle(frame, (cx, cy - radius - max(2, radius // 2)), max(1, radius // 6), (60, 200, 255), -1)
        # desenhar direção com seta
        if getattr(agent, 'direction', None) is not None:
            dir_map = {'N': (0, -1), 'S': (0, 1), 'L': (1, 0), 'O': (-1, 0)}
            d = dir_map.get(agent.direction)
            if d:
                dx, dy = d
                tip = (int(cx + dx * radius * 1.1), int(cy + dy * radius * 1.1))
                cv2.arrowedLine(frame, (cx, cy), tip, (30, 30, 30), 2, tipLength=0.3)

    # rodapé com texto de estado (inclui total_score = food*10 - steps)
    steps_val = getattr(agent, 'steps', 0)
    food_val = getattr(agent, 'food_collected', 0)
    total_food = getattr(agent, 'total_food', 0)
    total_score = food_val * 10 - steps_val
    status = f"Steps: {steps_val}  Food: {food_val}/{total_food}  Score: {total_score}"
    # desenhar um retângulo semitransparente como fundo do texto para melhor leitura
    overlay = frame.copy()
    text_h = 18
    cv2.rectangle(overlay, (0, img_h - text_h - 8), (img_w, img_h), (10, 10, 10), -1)
    alpha = 0.45
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
    cv2.putText(frame, status, (6, img_h - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (240, 240, 240), 1, cv2.LINE_AA)

    return frame


class VideoRecorder:
    def __init__(self, out_path, frame_size, fps=5, fourcc='mp4v'):
        """Inicializa writer OpenCV.

        out_path: caminho do arquivo de saída (.mp4 recomendado)
        frame_size: (width, height) em pixels
        fps: frames por segundo
        fourcc: codec (padrão 'mp4v')
        """
        fourcc_factory = getattr(cv2, "VideoWriter_fourcc", None) or cv2.VideoWriter.fourcc
        fourcc_code = fourcc_factory(*fourcc)
        self.writer = cv2.VideoWriter(out_path, fourcc_code, fps, frame_size)
        if not self.writer.isOpened():
            raise RuntimeError(f"Failed to initialize video writer at '{out_path}' with codec '{fourcc}'.")

    def write_frame(self, frame):
        # frame deve ser BGR com shape (height, width, 3)
        self.writer.write(frame)

    def release(self):
        self.writer.release()
