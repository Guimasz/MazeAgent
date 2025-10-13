import cv2
import numpy as np

# Paleta de cores moderna e vibrante (BGR)
COLOR_MAP = {
    'X': (45, 52, 54),       # parede - cinza moderno escuro
    '_': (245, 246, 250),    # caminho - branco suave
    'o': (60, 70, 230),      # comida - vermelho da maçã
    'E': (255, 179, 71),     # entrada - azul céu
    'S': (147, 112, 219),    # saída - roxo suave
}

# Cores para elementos visuais
AGENT_COLOR = (239, 154, 154)       # rosa coral
AGENT_EYES = (33, 33, 33)           # preto quase puro
AGENT_ANTENNA = (130, 224, 170)     # verde menta
SHADOW_COLOR = (0, 0, 0)            # sombra preta
GRID_COLOR = (189, 195, 199)        # cinza claro
TEXT_BG = (44, 62, 80)              # azul escuro moderno
TEXT_COLOR = (236, 240, 241)        # branco suave


def add_gradient(img, top_left, bottom_right, color_start, color_end):
    """Adiciona gradiente suave em uma região retangular."""
    x1, y1 = top_left
    x2, y2 = bottom_right
    h = y2 - y1
    w = x2 - x1
    
    if h <= 0 or w <= 0:
        return
    
    overlay = img[y1:y2, x1:x2].copy()
    for i in range(h):
        alpha = i / h
        color = tuple(int(color_start[j] * (1 - alpha) + color_end[j] * alpha) for j in range(3))
        cv2.rectangle(overlay, (0, i), (w, i + 1), color, -1)
    img[y1:y2, x1:x2] = overlay


def add_shadow(img, center, radius, intensity=0.3):
    """Adiciona sombra suave circular."""
    overlay = img.copy()
    shadow_color = tuple(int(c * intensity) for c in SHADOW_COLOR)
    cv2.circle(overlay, center, radius, shadow_color, -1)
    cv2.addWeighted(overlay, 0.4, img, 0.6, 0, img)


def maze_to_frame(maze, agent, cell_size=48, draw_grid=True, show_visited=True):
    """Converte o estado atual do labirinto + agente em um frame moderno e detalhado (BGR numpy array).

    Params
    ------
    maze : list[list[str]]
        Matrizes de caracteres do ambiente (cada linha é lista de chars).
    agent : objeto
        Deve expor `position` (x,y), `steps`, `food_collected`, `total_food` e opcionalmente `visit_counts`.
    cell_size : int
        Tamanho (em pixels) de cada célula quadrada (padrão: 48 para melhor qualidade).
    draw_grid : bool
        Se True, desenha linhas de grade sutis entre células.
    show_visited : bool
        Se True, indica células visitadas com transparência.
    """

    h = len(maze)
    w = max(len(r) for r in maze) if h > 0 else 0

    # Dimensões do frame com margem para HUD
    margin_top = 60
    margin_bottom = 80
    img_h = h * cell_size + margin_top + margin_bottom
    img_w = w * cell_size
    
    # Fundo com gradiente sutil
    frame = np.ones((img_h, img_w, 3), dtype=np.uint8) * 240
    add_gradient(frame, (0, 0), (img_w, img_h), (250, 250, 255), (240, 245, 250))

    # Offset para desenho do labirinto
    offset_y = margin_top

    # Células visitadas (se disponível)
    visit_counts = getattr(agent, 'visit_counts', {})
    max_visits = max(visit_counts.values()) if visit_counts else 1

    # preencher células com visuais aprimorados
    for y, row in enumerate(maze):
        for x, ch in enumerate(row):
            x0 = x * cell_size
            y0 = y * cell_size + offset_y
            
            # Fundo da célula com bordas arredondadas
            bg = COLOR_MAP.get(ch, (200, 200, 200))
            
            # Indicador de células visitadas
            if show_visited and (x, y) in visit_counts and ch == '_':
                visits = visit_counts[(x, y)]
                intensity = min(visits / max(3, max_visits * 0.3), 1.0)
                # Tom mais escuro para células muito visitadas
                bg = tuple(int(c * (1 - intensity * 0.3)) for c in bg)
            
            cv2.rectangle(frame, (x0 + 1, y0 + 1), (x0 + cell_size - 2, y0 + cell_size - 2), bg, -1)
            
            # Bordas sutis para profundidade
            if ch != 'X':
                border_color = tuple(int(c * 0.85) for c in bg)
                cv2.rectangle(frame, (x0 + 1, y0 + 1), (x0 + cell_size - 2, y0 + cell_size - 2), border_color, 1)

            # desenhar ícones modernos
            cx = x0 + cell_size // 2
            cy = y0 + cell_size // 2
            r = max(4, int(cell_size * 0.32))

            if ch == 'o':
                # Maçã vermelha realista com sombra e folha
                add_shadow(frame, (cx, cy + 3), r + 3, 0.2)
                
                # Corpo da maçã - vermelho com gradiente
                for i in range(r, 0, -1):
                    alpha = i / r
                    # Gradiente de vermelho mais escuro embaixo para mais claro em cima
                    red_dark = (40, 50, 200)    # BGR: vermelho escuro
                    red_light = (60, 70, 240)   # BGR: vermelho mais claro
                    color = tuple(int(red_dark[j] * (1 - alpha * 0.6) + red_light[j] * (alpha * 0.6)) for j in range(3))
                    cv2.circle(frame, (cx, cy), i, color, -1)
                
                # Brilho realista (highlight)
                highlight_x = cx - r // 3
                highlight_y = cy - r // 3
                cv2.circle(frame, (highlight_x, highlight_y), max(2, r // 3), (180, 180, 255), -1)
                cv2.circle(frame, (highlight_x - 1, highlight_y - 1), max(1, r // 5), (255, 255, 255), -1)
                
                # Folha verde no topo
                leaf_center_x = cx + r // 4
                leaf_center_y = cy - r - 2
                leaf_w = max(4, r // 2)
                leaf_h = max(6, int(r * 0.7))
                
                # Folha com elipse rotacionada
                cv2.ellipse(frame, (leaf_center_x, leaf_center_y), (leaf_w, leaf_h), 
                           -25, 0, 360, (60, 150, 80), -1)  # Verde escuro
                # Nervura da folha
                cv2.line(frame, (leaf_center_x, leaf_center_y - leaf_h // 2), 
                        (leaf_center_x, leaf_center_y + leaf_h // 2), (40, 120, 60), 1)
                
                # Cabinho/talo marrom
                stem_top_y = cy - r
                stem_bottom_y = leaf_center_y + leaf_h // 3
                cv2.line(frame, (cx, stem_top_y), (leaf_center_x, stem_bottom_y), 
                        (50, 80, 100), max(1, cell_size // 24))


            elif ch == 'E':
                # Entrada: porta moderna com gradiente
                door_w = int(cell_size * 0.55)
                door_h = int(cell_size * 0.8)
                x1 = cx - door_w // 2
                y1 = cy - door_h // 2
                x2 = x1 + door_w
                y2 = y1 + door_h
                add_shadow(frame, (cx, cy + 2), door_w // 2 + 3, 0.2)
                add_gradient(frame, (x1, y1), (x2, y2), (255, 200, 100), (255, 150, 50))
                cv2.rectangle(frame, (x1, y1), (x2, y2), (200, 130, 40), 3)
                # Maçaneta brilhante
                knob_x = x2 - door_w // 5
                cv2.circle(frame, (knob_x, cy), max(2, door_w // 10), (255, 220, 100), -1)
                cv2.circle(frame, (knob_x, cy), max(2, door_w // 10), (180, 140, 50), 2)

            elif ch == 'S':
                # Saída: bandeira ondulante com gradiente
                pole_h = int(cell_size * 0.75)
                pole_x = cx - int(cell_size * 0.25)
                pole_y1 = cy - pole_h // 2
                pole_y2 = pole_y1 + pole_h
                # Poste com gradiente
                for i in range(max(2, cell_size // 10)):
                    cv2.line(frame, (pole_x + i, pole_y1), (pole_x + i, pole_y2), 
                            (100 - i * 10, 100 - i * 10, 100 - i * 10), 1)
                # Bandeira com curva
                flag_w = int(cell_size * 0.5)
                flag_h = int(cell_size * 0.3)
                pts = np.array([
                    (pole_x + 2, pole_y1 + 3),
                    (pole_x + flag_w, pole_y1 + flag_h // 2 - 2),
                    (pole_x + 2, pole_y1 + flag_h + 3)
                ], np.int32)
                add_shadow(frame, (pole_x + flag_w // 2, pole_y1 + flag_h // 2 + 2), flag_w // 2, 0.1)
                cv2.fillPoly(frame, [pts], (100, 80, 200))
                cv2.polylines(frame, [pts], True, (80, 60, 160), 2)
                # Padrão xadrez na bandeira
                for i in range(3):
                    sq_y = pole_y1 + 6 + i * flag_h // 4
                    cv2.rectangle(frame, (pole_x + 4 + (i % 2) * 6, sq_y), 
                                (pole_x + 9 + (i % 2) * 6, sq_y + 4), (255, 255, 255), -1)

            elif ch == 'X':
                # Parede: textura de tijolo moderna
                brick_h = max(3, cell_size // 6)
                brick_w = max(4, cell_size // 4)
                for row_idx in range(0, cell_size, brick_h):
                    offset = (brick_w // 2) if ((row_idx // brick_h) % 2) else 0
                    for col_idx in range(-offset, cell_size, brick_w):
                        if col_idx >= 0 and col_idx + brick_w <= cell_size:
                            bx1 = x0 + col_idx + 1
                            by1 = y0 + row_idx + 1
                            bx2 = min(x0 + col_idx + brick_w - 1, x0 + cell_size - 1)
                            by2 = min(y0 + row_idx + brick_h - 1, y0 + cell_size - 1)
                            cv2.rectangle(frame, (bx1, by1), (bx2, by2), (55, 62, 64), -1)
                            cv2.rectangle(frame, (bx1, by1), (bx2, by2), (35, 42, 44), 1)

    # Grade moderna (opcional)
    if draw_grid:
        for xi in range(w + 1):
            cv2.line(frame, (xi * cell_size, offset_y), (xi * cell_size, offset_y + h * cell_size), GRID_COLOR, 1)
        for yi in range(h + 1):
            cv2.line(frame, (0, offset_y + yi * cell_size), (img_w, offset_y + yi * cell_size), GRID_COLOR, 1)

    # Agente: robô moderno com sombra e detalhes
    if getattr(agent, 'position', None) is not None:
        ax, ay = agent.position
        cx = int(ax * cell_size + cell_size / 2)
        cy = int(ay * cell_size + cell_size / 2 + offset_y)
        radius = max(3, int(cell_size * 0.38))
        
        # Sombra do agente
        add_shadow(frame, (cx, cy + 4), radius + 4, 0.25)
        
        # Corpo do robô com gradiente
        body_top = cy - radius
        body_bottom = cy + radius
        add_gradient(frame, (cx - radius, body_top), (cx + radius, body_bottom), 
                    tuple(int(c * 1.1) for c in AGENT_COLOR), AGENT_COLOR)
        cv2.rectangle(frame, (cx - radius, cy - radius), (cx + radius, cy + radius), 
                     tuple(int(c * 0.8) for c in AGENT_COLOR), 2)
        
        # Olhos expressivos
        eye_y = cy - radius // 3
        eye_spacing = radius // 2
        eye_size = max(2, radius // 4)
        # Olho esquerdo
        cv2.circle(frame, (cx - eye_spacing, eye_y), eye_size + 1, (255, 255, 255), -1)
        cv2.circle(frame, (cx - eye_spacing, eye_y), eye_size, AGENT_EYES, -1)
        # Olho direito
        cv2.circle(frame, (cx + eye_spacing, eye_y), eye_size + 1, (255, 255, 255), -1)
        cv2.circle(frame, (cx + eye_spacing, eye_y), eye_size, AGENT_EYES, -1)
        
        # Boca sorridente
        mouth_y = cy + radius // 4
        cv2.ellipse(frame, (cx, mouth_y), (radius // 2, radius // 4), 0, 0, 180, AGENT_EYES, 2)
        
        # Antena com luz pulsante
        antenna_h = max(3, radius // 2)
        cv2.line(frame, (cx, cy - radius), (cx, cy - radius - antenna_h), (120, 120, 120), 2)
        cv2.circle(frame, (cx, cy - radius - antenna_h), max(2, radius // 5), AGENT_ANTENNA, -1)
        cv2.circle(frame, (cx, cy - radius - antenna_h), max(2, radius // 5), 
                  tuple(int(c * 0.7) for c in AGENT_ANTENNA), 1)
        # Brilho na antena
        cv2.circle(frame, (cx - 1, cy - radius - antenna_h - 1), max(1, radius // 8), (255, 255, 255), -1)
        
        # Seta de direção moderna
        if getattr(agent, 'direction', None) is not None:
            dir_map = {'N': (0, -1), 'S': (0, 1), 'L': (1, 0), 'O': (-1, 0)}
            d = dir_map.get(agent.direction)
            if d:
                dx, dy = d
                arrow_len = radius * 1.3
                tip = (int(cx + dx * arrow_len), int(cy + dy * arrow_len))
                cv2.arrowedLine(frame, (cx, cy), tip, (50, 50, 50), 3, tipLength=0.35)
                cv2.arrowedLine(frame, (cx, cy), tip, (100, 255, 200), 2, tipLength=0.35)

    # HUD superior: título e informações
    cv2.rectangle(frame, (0, 0), (img_w, margin_top), TEXT_BG, -1)
    title = "MAZE AGENT - Intelligent Navigation"
    cv2.putText(frame, title, (20, 35), cv2.FONT_HERSHEY_DUPLEX, 0.8, TEXT_COLOR, 2, cv2.LINE_AA)
    
    # HUD inferior: estatísticas detalhadas com ícones
    steps_val = getattr(agent, 'steps', 0)
    food_val = getattr(agent, 'food_collected', 0)
    total_food = getattr(agent, 'total_food', 0)
    total_score = food_val * 10 - steps_val
    
    # Fundo do HUD inferior
    cv2.rectangle(frame, (0, img_h - margin_bottom), (img_w, img_h), TEXT_BG, -1)
    
    # Barra de progresso de comida
    bar_x = 20
    bar_y = img_h - margin_bottom + 20
    bar_w = img_w - 40
    bar_h = 20
    progress = food_val / max(1, total_food)
    
    # Fundo da barra
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (80, 90, 100), -1)
    # Progresso
    progress_w = int(bar_w * progress)
    if progress_w > 0:
        gradient_start = (100, 200, 150)
        gradient_end = (100, 255, 180)
        for i in range(progress_w):
            alpha = i / max(1, progress_w)
            color = tuple(int(gradient_start[j] * (1 - alpha) + gradient_end[j] * alpha) for j in range(3))
            cv2.line(frame, (bar_x + i, bar_y), (bar_x + i, bar_y + bar_h), color, 1)
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), TEXT_COLOR, 2)
    
    # Texto da barra
    bar_text = f"Food Collected: {food_val}/{total_food}"
    cv2.putText(frame, bar_text, (bar_x + bar_w // 2 - 80, bar_y + 15), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, TEXT_COLOR, 1, cv2.LINE_AA)
    
    # Informações adicionais
    info_y = img_h - margin_bottom + 55
    steps_text = f"Steps: {steps_val}"
    score_text = f"Score: {total_score}"
    
    cv2.putText(frame, steps_text, (bar_x, info_y), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, TEXT_COLOR, 1, cv2.LINE_AA)
    cv2.putText(frame, score_text, (bar_x + 200, info_y), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, TEXT_COLOR, 1, cv2.LINE_AA)
    
    # Indicador de direção
    dir_text = f"Direction: {getattr(agent, 'direction', 'N')}"
    cv2.putText(frame, dir_text, (bar_x + 400, info_y), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, TEXT_COLOR, 1, cv2.LINE_AA)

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
