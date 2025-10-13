import time
from enviroment import Enviroment
from agent import Agent
from video_utils import maze_to_frame, VideoRecorder

MAZE_PATH = 'maze.txt'


def record_run(output_path='run.mp4', fps=5, cell_size=48, max_steps=1000):
    env = Enviroment(MAZE_PATH)
    agent = Agent(env.total_food, env.start_pos)

    # frame size inferido com margens para HUD
    h = len(env.maze)
    w = max(len(r) for r in env.maze) if h > 0 else 0
    margin_top = 60
    margin_bottom = 80
    frame_h = h * cell_size + margin_top + margin_bottom
    frame_w = w * cell_size

    recorder = VideoRecorder(output_path, (frame_w, frame_h), fps=fps)

    step = 0
    while step < max_steps:
        sensor = env.get_sensor(agent.position, agent.direction)
        agent.save_memory(sensor)
        agent.set_direction(sensor)
        agent.move()
        if env.check_eaten_food(agent.position):
            agent.collect_food()

        # desenhar e gravar frame com visuais aprimorados
        frame = maze_to_frame(env.maze, agent, cell_size=cell_size, draw_grid=True, show_visited=True)
        recorder.write_frame(frame)

        # condição de saída: comida coletada e posição na saída
        if agent.food_collected >= env.total_food:
            path = agent.find_shortest_end_path()
            if path is not None:
                for d in path:
                    agent.direction = d
                    sensor = env.get_sensor(agent.position, agent.direction)
                    agent.save_memory(sensor)
                    agent.move()
                    env.check_eaten_food(agent.position)
                    frame = maze_to_frame(env.maze, agent, cell_size=cell_size, draw_grid=True, show_visited=True)
                    recorder.write_frame(frame)
                break

        step += 1

    recorder.release()
    print(f"Saved video to {output_path}")


if __name__ == '__main__':
    record_run()
