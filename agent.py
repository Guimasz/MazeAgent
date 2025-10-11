
from collections import deque, namedtuple
from typing import Dict, Optional, Tuple


class Agent():
    
    def __init__(self, total_food, start_pos):
        self.total_food = total_food
        self.food_collected = 0
        self.direction = 'N' # direção inicial nao importa
        self.position = start_pos
        self.steps = 0
        self.score = 0
        self.memory = {}  # mapa parcial conhecido: (x,y) -> 'X','_','o'
        self.previous_position = None
        self.visit_counts = {start_pos: 1}  # guarda posições visitadas e quantas vezes
        
        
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

    
    def set_direction(self, sensor_data, smell_data=None):
        """Atualiza `self.direction` combinando sensor visual 3x3 e cheiro.

    Estratégia (priorizada):
    1) Se há comida adjacente, mova-se para ela.
    2) Usar o cheiro para priorizar direções com maior concentração de comida.
    3) Se houver comida em alguma diagonal e mais de um caminho possível, escolha o caminho que aproxima mais da comida visível.
    4) Se não houver comida ao redor, prefira células adjacentes ainda não visitadas.
    5) Na falta de opções novas, escolha qualquer direção possível (não parede).
        """

        # Mapeamento de direções: cada direção contém o deslocamento (dx, dy) e posição no sensor 3x3
        DIRECTIONS = {
            'N': {'dx': 0, 'dy': -1, 'sensor_row': 0, 'sensor_col': 1},  # Norte
            'S': {'dx': 0, 'dy': 1,  'sensor_row': 2, 'sensor_col': 1},  # Sul
            'O': {'dx': -1, 'dy': 0, 'sensor_row': 1, 'sensor_col': 0},  # Oeste
            'L': {'dx': 1,  'dy': 0, 'sensor_row': 1, 'sensor_col': 2},  # Leste
        }
        
        # Ordem de prioridade para desempate (N > L > S > O)
        PRIORITY_ORDER = ['N', 'L', 'S', 'O']
        priority_index = {direction: idx for idx, direction in enumerate(PRIORITY_ORDER)}

        # Posições diagonais no sensor 3x3 e seus deslocamentos
        DIAGONALS = [
            {'dx': -1, 'dy': -1, 'sensor_row': 0, 'sensor_col': 0},  # Noroeste
            {'dx': 1,  'dy': -1, 'sensor_row': 0, 'sensor_col': 2},  # Nordeste
            {'dx': -1, 'dy': 1,  'sensor_row': 2, 'sensor_col': 0},  # Sudoeste
            {'dx': 1,  'dy': 1,  'sensor_row': 2, 'sensor_col': 2},  # Sudeste
        ]

        # Candidate é um registro leve para legibilidade: direction, position, visit_count, is_new, potential
        Candidate = namedtuple('Candidate', ['direction', 'position', 'visit_count', 'is_new', 'potential', 'smell'])

        agent_x, agent_y = self.position
        walkable_directions = []  # Direções que não são parede
        candidates = []  # Lista de Candidate

        # PASSO 1: Verificar comida adjacente e coletar informações de cada direção
        for direction in PRIORITY_ORDER:
            info = DIRECTIONS[direction]
            
            # Ler célula do sensor (com proteção contra índice inválido)
            try:
                cell_content = sensor_data[info['sensor_row']][info['sensor_col']]
            except (IndexError, TypeError):
                cell_content = 'X'  # Tratar erro como parede

            # Ignorar paredes
            if cell_content == 'X':
                continue

            smell_value = 0
            if smell_data is not None:
                try:
                    smell_value = smell_data[info['sensor_row']][info['sensor_col']]
                except (IndexError, TypeError):
                    smell_value = 0

            # Calcular posição absoluta da célula vizinha
            neighbor_pos = (agent_x + info['dx'], agent_y + info['dy'])
            walkable_directions.append((direction, neighbor_pos))

            # PRIORIDADE MÁXIMA: comida adjacente - escolher imediatamente
            if cell_content == 'o':
                self.direction = direction
                return

            # Guardar metadados para análise posterior
            candidates.append(Candidate(
                direction=direction,
                position=neighbor_pos,
                visit_count=self.visit_counts.get(neighbor_pos, 0),
                is_new=neighbor_pos not in self.visit_counts,
                potential=self._estimate_future_opportunities(neighbor_pos),
                smell=smell_value
            ))

        # PASSO 2: Utilizar cheiro para privilegiar direções promissoras
        if candidates and smell_data is not None:
            smell_candidates = [c for c in candidates if c.smell > 0]
            if smell_candidates:
                new_smell = [c for c in smell_candidates if c.is_new]
                pool = new_smell if new_smell else [c for c in smell_candidates if self.previous_position != c.position]

                def smell_score(cand: Candidate):
                    effective_smell = cand.smell / ((cand.visit_count + 1) ** 2)
                    return (
                        effective_smell + cand.potential / 2,
                        -cand.visit_count,
                        -priority_index[cand.direction]
                    )

                if pool:
                    best_smell = max(pool, key=smell_score)
                    if best_smell.smell / ((best_smell.visit_count + 1) ** 2) > 0.1:
                        self.direction = best_smell.direction
                        return

        # PASSO 3: Se há comida em diagonal, escolher direção que aproxima mais
        if len(walkable_directions) > 1:
            food_diagonals = []
            
            # Identificar comida nas diagonais
            for diag in DIAGONALS:
                try:
                    if sensor_data[diag['sensor_row']][diag['sensor_col']] == 'o':
                        diagonal_pos = (agent_x + diag['dx'], agent_y + diag['dy'])
                        food_diagonals.append(diagonal_pos)
                except (IndexError, TypeError):
                    pass

            # Se encontrou comida diagonal, escolher direção que minimiza distância Manhattan
            if food_diagonals:
                best_direction = None
                min_distance = float('inf')

                for direction, neighbor_pos in walkable_directions:
                    # Distância até a comida diagonal mais próxima
                    distance = min(
                        abs(neighbor_pos[0] - food_x) + abs(neighbor_pos[1] - food_y)
                        for food_x, food_y in food_diagonals
                    )
                    
                    if distance < min_distance:
                        min_distance = distance
                        best_direction = direction

                if best_direction:
                    self.direction = best_direction
                    return

        # PASSO 4: Escolher melhor célula usando logica de priorização
        if candidates:
            new_cells = [c for c in candidates if c.is_new]

            # Função de ordenação: prioriza potencial, evita revisitas, evita retrocesso, usa ordem de prioridade
            def score_candidate(cand: Candidate):

                is_backtrack = (self.previous_position == cand.position)
                smell_bonus = cand.smell / ((cand.visit_count + 1) ** 2)

                return (
                    cand.potential + smell_bonus,  # áreas promissoras com leve bônus de cheiro
                    1 if cand.is_new else 0,        # preferir células novas
                    0 if is_backtrack else 1,       # evitar retrocesso imediato
                    -cand.visit_count,              # menos visitada
                    -priority_index[cand.direction] # ordem de prioridade
                )

            # Escolher célula nova com melhor score
            if new_cells:
                best = max(new_cells, key=score_candidate) #key representa o criterio e max escolhe o maior segundo o criterio
                self.direction = best.direction
                return

            # Se não há células novas, escolher a melhor entre as já visitadas
            best = max(candidates, key=score_candidate) 
            self.direction = best.direction
            return

        # FALLBACK: se nenhuma direção é navegável, manter Norte
        self.direction = 'N'

        
        
    def _estimate_future_opportunities(self, target):
        """Gera uma pontuação para determinar celulas mais promissoras."""

        offsets = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        score = 0.0

        for dx, dy in offsets:
            neighbor = (target[0] + dx, target[1] + dy)
            tile = self.memory.get(neighbor)

            if tile is None:
                score += 1.0
            elif tile != 'X':
                if neighbor not in self.visit_counts:
                    score += 0.7
                else:
                    score += 0.2

        return score

    
    def find_shortest_end_path(self):
        """Retorna o caminho (direções) mais curto conhecido até 'S'.

        - Usa BFS sobre o mapa parcial `self.memory` para encontrar a célula marcada
          com 'S'. Se encontrada, retorna a lista de direções a seguir a partir da
          posição atual.
        - Se a saída não está no mapa conhecido, retorna ``None``.

        Nota: não altera o estado do agente (apenas calcula e retorna o caminho).
        """

        # Se não conhecemos nenhuma célula do mapa, nada a fazer
        if not self.memory:
            return None

        # Todas as posições que já foram marcadas como saída no mapa parcial
        exit_positions = {coord for coord, value in self.memory.items() if value == 'S'}
        if not exit_positions:
            return None

        # Mapeamento de direções para deslocamentos (dx, dy)
        direction_steps = {'N': (0, -1), 'S': (0, 1), 'O': (-1, 0), 'L': (1, 0)}

        # BFS inicializado com a posição atual
        start = self.position
        queue = deque([start])

        # parent map: parent[pos] = posição anterior no caminho (None para start)
        parent: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start: None}
        # parent_dir: direção usada para chegar em `pos` a partir do parent
        parent_dir: Dict[Tuple[int, int], str] = {}

        # Função utilitária: verifica se uma célula é navegável (conhecida e não parede)
        def is_walkable(coord: Tuple[int, int]) -> bool:
            tile = self.memory.get(coord)
            return (tile is not None) and (tile != 'X')

        # BFS: enfileiramos apenas posições; ao descobrir um vizinho registramos seu pai
        while queue:
            current = queue.popleft()

            # Explorar vizinhos ortogonais na ordem N, S, O, L
            for dir_name, (dx, dy) in direction_steps.items():
                neighbor = (current[0] + dx, current[1] + dy)

                # ignorar se já descoberto ou não navegável
                if neighbor in parent:
                    continue
                if not is_walkable(neighbor):
                    continue

                # registrar parent e direção usada para chegar aqui
                parent[neighbor] = current
                parent_dir[neighbor] = dir_name

                # se este vizinho é uma saída, reconstruir o caminho via parents
                if neighbor in exit_positions:
                    # reconstruir direções do destino até a origem (em ordem reversa)
                    rev_dirs = []
                    node: Tuple[int, int] = neighbor
                    
                    # Subir pelos parents até atingir start (parent == None).
                    while True:
                        prev_node = parent.get(node)
                        if prev_node is None:
                            break
                        # direção usada para chegar em `node` pode não existir em casos inesperados
                        dir_to_node = parent_dir.get(node)
                        if dir_to_node is None:
                            # mapeamento inconsistente: interromper reconstrução
                            break
                        rev_dirs.append(dir_to_node)
                        node = prev_node
                    path_dirs = list(reversed(rev_dirs))

                    return path_dirs

                # enfileirar para exploração posterior
                queue.append(neighbor)

        # Não encontrou nenhum caminho conhecido até a saída
        return None


    
  
        
        
        

        





    





