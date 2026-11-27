import numpy as np
from moduller.agent import Agent

def calculate_fitness(agent, goal):
    # calculate distance to the goal
    dist = np.hypot(goal[0] - agent.x, goal[1] - agent.y)
    # give points for getting closer and exploring new cells
    fitness = (10.0 / (dist + 1.0)) + (len(agent.visited_cells) * 0.5)
    
    # big bonus if the agent reaches the goal
    if agent.reached_goal:
        fitness += 50.0 + (200.0 / (agent.steps + 1))
        
    return fitness

def mutate_array(arr, rate, scale):
    # small normal mutations
    mask = np.random.rand(*arr.shape) < rate
    noise = np.random.randn(*arr.shape) * scale
    
    # rare big mutation (2% chance for a big jump or blind agent)
    big_mask = np.random.rand(*arr.shape) < 0.02
    big_noise = np.random.randn(*arr.shape) * 1.5
    
    return arr + (mask * noise) + (big_mask * big_noise)

def crossover(parent1, parent2, start_pos):
    # create a child by mixing genes from two parents
    child = Agent(start_pos)
    
    for attr in ['w1', 'b1', 'w2', 'b2']:
        p1_gene = getattr(parent1, attr)
        p2_gene = getattr(parent2, attr)
        # flip a coin for each weight
        coin = np.random.rand(*p1_gene.shape) < 0.5
        setattr(child, attr, np.where(coin, p1_gene, p2_gene))
        
    return child

def evolve(population, maze, mutation_rate=0.15, mutation_scale=0.3):
    # score and sort all agents from best to worst
    scored = [(calculate_fitness(agent, maze.goal), agent) for agent in population]
    scored.sort(key=lambda x: x[0], reverse=True)
    
    best_fitness = scored[0][0]
    reached_count = sum(1 for a in population if a.reached_goal)
    
    # keep the best 20% alive, eliminate the rest
    elite_count = max(2, len(population) // 5)
    elites = [agent for _, agent in scored[:elite_count]]
    
    new_population = []
    
    # copy elites to the next generation without changes
    for elite in elites:
        clone = Agent(maze.start)
        clone.w1 = elite.w1.copy()
        clone.b1 = elite.b1.copy()
        clone.w2 = elite.w2.copy()
        clone.b2 = elite.b2.copy()
        new_population.append(clone)
        
    # fill the rest with children from two random elites + mutation
    while len(new_population) < len(population):
        p1, p2 = np.random.choice(elites, 2, replace=False)
        child = crossover(p1, p2, maze.start)
        child.w1 = mutate_array(child.w1, mutation_rate, mutation_scale)
        child.b1 = mutate_array(child.b1, mutation_rate, mutation_scale)
        child.w2 = mutate_array(child.w2, mutation_rate, mutation_scale)
        child.b2 = mutate_array(child.b2, mutation_rate, mutation_scale)
        new_population.append(child)
        
    return new_population, best_fitness, reached_count