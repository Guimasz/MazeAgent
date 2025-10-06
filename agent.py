
from collections import deque


class Agent():
    
    def __init__(self, total_food, start_pos):
        self.total_food = total_food
        self.food_collected = 0
        self.direction = 'N' # direção inicial nao importa
        self.position = start_pos
        self.steps = 0
        self.score = 0
        self.memory = {}  # mapa parcial conhecido: (x,y) -> 'X','_','o'
        self.visited = {start_pos}  # conjunto de posições visitadas
        self.previous_position = None
        self.visit_counts = {start_pos: 1}
        
        
    def collect_food(self):
        if self.food_collected < self.total_food:
            self.food_collected += 1
        

    def move(self):
        direction = self.direction
        x, y = self.position
        
        self.previous_position = self.position

        if direction == 'N':
            self.position = (x, y - 1) # mover para norte (y diminui)
        elif direction == 'S':
            self.position = (x, y + 1) # mover para sul (y aumenta)
        elif direction == 'O':
            self.position = (x - 1, y) # mover para oeste (x diminui)
        elif direction == 'L':
            self.position = (x + 1, y) # mover para leste (x aumenta)
        self.steps += 1
        self.visited.add(self.position)
        self.visit_counts[self.position] = self.visit_counts.get(self.position, 0) + 1
        
        return self.position
    
    
    
    def save_memory(self, sensor_data):
        """Atualiza o mapa parcial (`self.memory`) com base no sensor 3x3.

        A posição atual do agente (`self.position`) é tratada como o centro do
        sensor. Cada célula da matriz 3x3 é projetada para a coordenada absoluta
        correspondente no labirinto, permitindo reconstruir o mapa original ao
        longo do tempo.

        Parâmetro
        ---------
        sensor_data : Sequence[Sequence[str]]
            Matriz 3x3 contendo os caracteres observados. O elemento central
            (sensor_data[1][1]) deve ser a direção do agente ou algum marcador
            equivalente; nos demais elementos esperamos os caracteres reais do
            labirinto (por exemplo: 'X', '_', 'o', 'E', 'S').
        """

        if sensor_data is None:
            return

        if len(sensor_data) != 3 or any(len(row) != 3 for row in sensor_data):
            raise ValueError("sensor_data deve ser uma matriz 3x3")

        if self.position is None:
            raise ValueError("self.position não foi definido antes de salvar memória")

        base_x, base_y = self.position

        for row_index in range(3):
            for col_index in range(3):
                delta_x = col_index - 1
                delta_y = row_index - 1
                absolute_pos = (base_x + delta_x, base_y + delta_y)

                observed_char = sensor_data[row_index][col_index]

                if row_index == 1 and col_index == 1:
                    # sempre marcar a posição atual como caminho (sobrescreve o que havia)
                    self.memory[absolute_pos] = '_'
                    continue

                self.memory[absolute_pos] = observed_char

    
    def set_direction(self, sensor_data):
        """Atualiza `self.direction` com base no sensor 3x3 e na memória interna.

        Estratégia (priorizada):
        1) Se há comida adjacente, mova-se para ela.
        2) Se houver comida em alguma diagonal e mais de um caminho possível, escolha o caminho que aproxima mais da comida visível.
        3) Se não houver comida ao redor, prefira células adjacentes ainda não visitadas.
        4) Na falta de opções novas, escolha qualquer direção possível (não parede).
        """

        directions_order = ['N', 'L', 'S', 'O']
        direction_priority = {d: idx for idx, d in enumerate(directions_order)}
    
        directions = {
            # norte: linha 0, coluna 1
            'N': {'dx': 0, 'dy': -1, 'sensor': (0, 1)},
            # sul: linha 2, coluna 1
            'S': {'dx': 0, 'dy': 1,  'sensor': (2, 1)},
            # oeste: linha 1, coluna 0
            'O': {'dx': -1, 'dy': 0,  'sensor': (1, 0)},
            # leste: linha 1, coluna 2
            'L': {'dx': 1,  'dy': 0,  'sensor': (1, 2)},
        }

        diagonals = [
            {'offset': (-1, -1), 'sensor': (0, 0)},  # NO (linha 0, coluna 0) - noroeste
            {'offset': (1, -1),  'sensor': (0, 2)},  # NE (linha 0, coluna 2) - nordeste
            {'offset': (-1, 1),  'sensor': (2, 0)},  # SO (linha 2, coluna 0) - sudoeste
            {'offset': (1, 1),   'sensor': (2, 2)},  # SE (linha 2, coluna 2) - sudeste
        ]

        agent_x, agent_y = self.position

        possible = []  # direções que não são parede
        candidate_info = []

        # 1) Buscar comida adjacente e coletar metadados
        for d in directions_order:
            info = directions[d]
            row_idx, col_idx = info['sensor']
            try:
                cell = sensor_data[row_idx][col_idx]
            except Exception:
                cell = 'X'

            if cell == 'X':
                continue

            target = (agent_x + info['dx'], agent_y + info['dy'])
            possible.append((d, target))

            if cell == 'o':
                self.direction = d
                return

            candidate_info.append({
                'direction': d,
                'target': target,
                'visit_count': self.visit_counts.get(target, 0),
                'is_unvisited': target not in self.visited,
                'potential': self._estimate_future_opportunities(target)
            })

        # 2) Comida nas diagonais: escolher direção que minimiza distância até ela
        if len(possible) > 1:
            diagonal_targets = []
            for diag in diagonals:
                row_idx, col_idx = diag['sensor']
                if sensor_data[row_idx][col_idx] == 'o':
                    dx, dy = diag['offset']
                    diagonal_targets.append((agent_x + dx, agent_y + dy))

            if diagonal_targets:
                best_dir = None
                best_score = None

                for d, target in possible:
                    score = min(abs(target[0] - fx) + abs(target[1] - fy) for fx, fy in diagonal_targets)
                    if best_score is None or score < best_score:
                        best_score = score
                        best_dir = d

                if best_dir is not None:
                    self.direction = best_dir
                    return

        # 3) Priorizar células novas
        if candidate_info:
            unvisited_candidates = [c for c in candidate_info if c['is_unvisited']]

            def candidate_key(c):
                return (
                    c['potential'],
                    -c['visit_count'],
                    0 if self.previous_position == c['target'] else 1,
                    -direction_priority[c['direction']]
                )

            if unvisited_candidates:
                best_unvisited = max(unvisited_candidates, key=candidate_key)
                self.direction = best_unvisited['direction']
                return

            # 4) Qualquer direção possível (preferir menos visitadas/potenciais)
            best_candidate = max(candidate_info, key=candidate_key)
            self.direction = best_candidate['direction']
            return

        # Retorno padrão (fallback determinístico)
        self.direction = 'N'

        
        
    def _estimate_future_opportunities(self, target):
        """Gera uma pontuação heurística para uma célula adjacente."""

        offsets = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        score = 0.0

        for dx, dy in offsets:
            neighbor = (target[0] + dx, target[1] + dy)
            tile = self.memory.get(neighbor)

            if tile is None:
                score += 1.0
            elif tile != 'X':
                if neighbor not in self.visited:
                    score += 0.7
                else:
                    score += 0.2

        return score

    
    def find_shortest_end_path(self):
        """Calcula e executa o caminho mais curto conhecido até a saída 'S'.

        Procura a célula marcada com 'S' em ``self.memory`` (presume-se que o
        mapa contenha apenas uma saída) e executa um BFS para descobrir a
        sequência mínima de passos até ela. Depois de encontrada, o agente
        percorre o caminho de fato (chamando ``self.move()``) e a função retorna
        as direções e as posições efetivamente visitadas.
        """

        if not self.memory:
            return None, []

        exit_positions = {coord for coord, value in self.memory.items() if value == 'S'}
        if not exit_positions:
            return None, []

        direction_steps = {
            'N': (0, -1),
            'S': (0, 1),
            'O': (-1, 0),
            'L': (1, 0),
        }

        queue = deque([(self.position, [])])
        explored_positions = {self.position} # conjunto de posições já exploradas(comeca com a posicao atual)

        def is_walkable(coord: tuple[int, int]) -> bool:
            tile = self.memory.get(coord)
            return tile is not None and tile != 'X'

        while queue:
            current_position, path_to_here = queue.popleft()

            if current_position in exit_positions:
                visited_along_path = []
                simulated_position = self.position

                for direction in path_to_here:
                    dx, dy = direction_steps[direction]
                    simulated_position = (simulated_position[0] + dx, simulated_position[1] + dy)
                    visited_along_path.append(simulated_position)

                return path_to_here, visited_along_path

            for direction_name, (dx, dy) in direction_steps.items():
                candidate_position = (current_position[0] + dx, current_position[1] + dy)

                if candidate_position in explored_positions:
                    continue
                if not is_walkable(candidate_position):
                    continue

                explored_positions.add(candidate_position)
                queue.append((candidate_position, path_to_here + [direction_name]))

        return None, []
       
        
       
   
  
        
        
        
        


    
