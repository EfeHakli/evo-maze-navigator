import pygame
import numpy as np
from moduller.maze import Maze
from moduller.agent import Agent
from moduller.evolution import evolve

CELL_SIZE = 60
GRID_SIZE = 10
WIDTH = GRID_SIZE * CELL_SIZE
HEIGHT = GRID_SIZE * CELL_SIZE

def draw_simulation(screen, font, maze, population, gen, step, fast_mode):
    screen.fill((240, 240, 240))

    # Draw walls (exact 1:1 grid match)
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            if maze.grid[y, x] == 1:
                pygame.draw.rect(screen, (30, 30, 35), (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Draw start and goal
    pygame.draw.circle(screen, (46, 204, 113), (int(maze.start[0] * CELL_SIZE), int(maze.start[1] * CELL_SIZE)), 12)
    pygame.draw.circle(screen, (241, 196, 15), (int(maze.goal[0] * CELL_SIZE), int(maze.goal[1] * CELL_SIZE)), 14)

    # Find best alive agent to draw its lidar rays
    alive_agents = [a for a in population if a.alive]
    if alive_agents:
        leader = min(alive_agents, key=lambda a: np.hypot(maze.goal[0] - a.x, maze.goal[1] - a.y))
        rays = maze.cast_rays(leader.x, leader.y, leader.angle)
        angles = [-60, -30, 0, 30, 60]
        for a, dist in zip(angles, rays):
            ray_angle = leader.angle + np.radians(a)
            end_x = (leader.x + np.cos(ray_angle) * (dist * 10.0)) * CELL_SIZE
            end_y = (leader.y + np.sin(ray_angle) * (dist * 10.0)) * CELL_SIZE
            pygame.draw.line(screen, (52, 152, 219), (leader.x * CELL_SIZE, leader.y * CELL_SIZE), (end_x, end_y), 2)

    # Draw agents
    for agent in population:
        px = int(agent.x * CELL_SIZE)
        py = int(agent.y * CELL_SIZE)
        if agent.reached_goal:
            pygame.draw.circle(screen, (46, 204, 113), (px, py), 7)
        elif agent.alive:
            pygame.draw.circle(screen, (41, 128, 185), (px, py), 6)
            hx = px + int(np.cos(agent.angle) * 10)
            hy = py + int(np.sin(agent.angle) * 10)
            pygame.draw.line(screen, (255, 255, 255), (px, py), (hx, hy), 2)
        else:
            pygame.draw.circle(screen, (231, 76, 60), (px, py), 3)

    # HUD Info
    info = f"Gen: {gen} | Alive: {len(alive_agents)}/{len(population)} | Step: {step} | [F] Fast: {'ON' if fast_mode else 'OFF'}"
    text_surface = font.render(info, True, (255, 255, 255))
    pygame.draw.rect(screen, (0, 0, 0), (5, 5, text_surface.get_width() + 10, 26))
    screen.blit(text_surface, (10, 10))

    pygame.display.flip()

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Neuro Maze Navigator - Evolutionary AI")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Consolas", 16, bold=True)

    maze = Maze()
    pop_size = 50
    generations = 100
    max_steps = 150
    fast_mode = False

    population = [Agent(maze.start) for _ in range(pop_size)]

    for gen in range(1, generations + 1):
        for step in range(1, max_steps + 1):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_f:
                    fast_mode = not fast_mode

            all_done = True
            for agent in population:
                agent.update(maze)
                if agent.alive and not agent.reached_goal:
                    all_done = False

            if not fast_mode or step % 10 == 0:
                draw_simulation(screen, font, maze, population, gen, step, fast_mode)
                if not fast_mode:
                    clock.tick(60)

            if all_done:
                break

        population, best_fit, reached = evolve(population, maze)
        print(f"Gen {gen:3d} | Best Fitness: {best_fit:6.2f} | Reached Goal: {reached}/{pop_size}")

    pygame.quit()

if __name__ == "__main__":
    main()