import sys


class Enviroment:
    def __init__(self, maze_path):
        self.file_path = maze_path
        self.maze = self.load_maze()
        
    def check_eaten_food(self, agent_position):
        """Verifica se há comida na posição atual do agente e remove do mapa."""
        x, y = agent_position

        if y < 0 or y >= len(self.maze):
            return False
        row = self.maze[y]
        if x < 0 or x >= len(row):
            return False

        if row[x] == 'o':
            row[x] = '_'
            return True

        return False    
        
    def get_sensor(self, agent_position, agent_direction):
        """Retorna uma matriz 3x3 com os caracteres ao redor do agente.

        agent_position: tupla (x,y)
        
        agent_direction: um caractere/label a ser colocado no centro (ex: 'N','S','L','O')

        Posições fora do mapa são tratadas como 'X' (parede).
        """
        agent_x, agent_y = agent_position

        def get_cell(x, y):
            
            # retorna o caractere do mapa ou 'X' se estiver fora dos limites
            if y < 0 or y >= len(self.maze):
                return 'X'
            row = self.maze[y]
            if x < 0 or x >= len(row):
                return 'X'
            return row[x]

        # construir a matriz 3x3 (linha por linha)
        sensor_data = []
        for dy in (-1, 0, 1):
            row = []
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    # centro = direção atual
                    row.append(agent_direction)
                else:
                    cx = agent_x + dx
                    cy = agent_y + dy
                    row.append(get_cell(cx, cy))
            sensor_data.append(row)

        return sensor_data
        
    def get_smell(self, agent_position):
        """Retorna uma matriz 3x3 com a contagem de comidas em cada direção.

        Cada célula (dx, dy) diferente de (0, 0) recebe o número de comidas
        encontradas ao longo da reta (ou diagonal) iniciando na posição do
        agente e avançando na direção correspondente. O centro é preenchido com
        zero apenas para manter o formato 3x3.
        """

        agent_x, agent_y = agent_position

        max_y = len(self.maze)

        def in_bounds(x, y):
            return 0 <= y < max_y and 0 <= x < len(self.maze[y])

        def count_food(dx, dy):
            if dx == 0 and dy == 0:
                return 0

            cx, cy = agent_x + dx, agent_y + dy
            count = 0
            while in_bounds(cx, cy):
                if self.maze[cy][cx] == 'X':
                    break
                if self.maze[cy][cx] == 'o':
                    count += 1
                cx += dx
                cy += dy
            return count

        smell_data = []
        for dy in (-1, 0, 1):
            row = []
            for dx in (-1, 0, 1):
                row.append(count_food(dx, dy))
            smell_data.append(row)

        return smell_data

     
    
    def load_maze(self):
        # resultado: lista de linhas, cada linha é lista de caracteres brutos
        maze = []

        # resetar/definir atributos úteis
        self.start_pos = None
        self.end_pos = None
        self.total_food = 0

        # abrir arquivo e ler linha a linha, mantendo os caracteres originais
        with open(self.file_path, 'r') as f:
            for y, raw_line in enumerate(f):
                line = raw_line.rstrip('\n')
                if line == '':
                    continue

                row = list(line)  # cada célula é um caractere: 'X','_','o','E','S', ...
                for x, ch in enumerate(row):
                    if ch == 'o':
                        self.total_food += 1
                    elif ch == 'E':
                        self.start_pos = (x, y)
                    elif ch == 'S':
                        self.end_pos = (x, y)

                maze.append(row)

        return maze

    def maze_print(self, agent):
        """Imprime o labirinto no terminal usando emojis (com fallback ASCII).

        Parameters
        ----------
        agent_position : tuple[int, int] | None
            Caso informado, desenha o agente nessa posição sem alterar ``self.maze``.
        use_emojis : bool
            Quando ``True`` (padrão), tenta usar símbolos coloridos. Se o terminal
            não suportar Unicode, cai automaticamente para a representação ASCII.
        """

        def supports_unicode():
            encoding = sys.stdout.encoding or "utf-8"
            try:
                "🤖".encode(encoding)
                return True
            except Exception:
                return False

        use_unicode = supports_unicode()

        emoji_map = {
            'X': '⬛️',
            '_': '⬜',
            'o': '🍏',
            'E': '🚪',
            'S': '🏁',
        }

        ascii_map = {
            'X': '#',
            '_': ' ',
            'o': 'o',
            'E': 'E',
            'S': 'S',
        }

        mapping = emoji_map if use_unicode else ascii_map
        agent_symbol = '🤖' if use_unicode else agent.direction

        for y, row in enumerate(self.maze):
            rendered = []
            for x, cell in enumerate(row):
                if agent.position is not None and (x, y) == agent.position:
                    rendered.append(agent_symbol)
                else:
                    rendered.append(mapping.get(cell, cell))
            print(''.join(rendered))
            

    