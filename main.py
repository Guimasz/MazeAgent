from enviroment import Enviroment
from agent import Agent
import time

MAZE_PATH = 'maze.txt'


def run(env, agent, max_steps=200):
    """Loop principal do agente.

    Ordem clara e segura:
    1) Ler sensor e salvar na memória
    2) Decidir direção (atualiza agent.direction)
    3) Mover localmente (agent.move atualiza agent.steps e agent.visited)
    4) Perguntar ao ambiente se havia comida na nova posição (env.check_eaten_food)
    5) Atualizar estatísticas e imprimir estado
    """

    # inicializa direção se ainda não definida
    if not hasattr(agent, 'direction') or agent.direction is None:
        agent.direction = 'N'

    
    while agent.steps < max_steps:
        # 1) sensor + salvar na memória
        sensor_data = env.get_sensor(agent.position, agent.direction)
        agent.save_memory(sensor_data)

        # 2) decidir próxima direção (atualiza agent.direction)
        agent.set_direction(sensor_data)

        # 3) mover localmente (atualiza agent.steps e agent.visited)
        agent.move()

        # 4) ambiente retira comida se houver na nova posição
        if env.check_eaten_food(agent.position):
            agent.collect_food()

        # 5) opcional: imprimir o mapa com o agente sobreposto
        env.maze_print(agent)
        print(f"Steps: {agent.steps}, Food collected: {agent.food_collected}/{agent.total_food}, Current score: {agent.food_collected * 10 - agent.steps}")
        # delay para visualização no terminal
        time.sleep(0.2)

        # se toda comida foi coletada, tentar caminho final até a saída conhecida
        if agent.food_collected >= env.total_food:
            path, positions = agent.find_shortest_end_path()
            if path is not None:
                for direction, expected_position in zip(path, positions):
                    agent.direction = direction
                    sensor_data = env.get_sensor(agent.position, agent.direction)
                    agent.save_memory(sensor_data)
                    agent.move()
                    env.check_eaten_food(agent.position)
                    env.maze_print(agent)
                    print(f"Steps: {agent.steps}, Food collected: {agent.food_collected}/{agent.total_food}, Current score: {agent.food_collected * 10 - agent.steps}")
                    time.sleep(0.2)
                break

        # se já está na saída, encerrar
        if agent.position == getattr(env, 'end_pos', None) and agent.food_collected >= env.total_food:
            break
        
    # pontuação / relatório final
    total_score = agent.food_collected * 10 - agent.steps
    print(f"Done. Steps: {agent.steps}, Food: {agent.food_collected}/{env.total_food}, FinalScore: {total_score}")



def main():
    env = Enviroment(MAZE_PATH)
    
    
    
    print(f"Total food: {env.total_food}, Start position: {env.start_pos}, End position: {env.end_pos}")
    agent = Agent(env.total_food, env.start_pos) #agente nao conhece o mapa, so o inicio 
    print("Maze loaded:")
    env.maze_print(agent=agent)
    
    print(f"Agent initialized at position: {agent.position} with {agent.total_food} food to collect.")
    
    run(env, agent)
    
    
    
    
if __name__ == "__main__": main()
