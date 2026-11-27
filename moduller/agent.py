import numpy as np

class Agent:
    def __init__(self, start_pos):
        self.x, self.y = start_pos
        self.angle = 0.0
        self.alive = True
        self.reached_goal = False
        self.visited_cells = set()
        self.steps = 0
        self.idle_steps = 0
        
        # Simple 3-layer neural network (6 inputs -> 6 hidden -> 2 outputs)
        self.w1 = np.random.randn(6, 6)
        self.b1 = np.random.randn(6)
        self.w2 = np.random.randn(6, 2)
        self.b2 = np.random.randn(2)

    # Feed-forward computation: 6 sensor inputs -> 2 motor commands
    def think(self, inputs):
        h = np.tanh(np.dot(inputs, self.w1) + self.b1)
        out = np.tanh(np.dot(h, self.w2) + self.b2)
        return out

    def update(self, maze):
        if not self.alive or self.reached_goal:
            return

        # Read obstacle distances from the sensors (raycast)
        rays = maze.cast_rays(self.x, self.y, self.angle)
        
        # Compute the direction to the goal
        dx = maze.goal[0] - self.x
        dy = maze.goal[1] - self.y
        goal_angle = np.arctan2(dy, dx) - self.angle
        goal_angle = (goal_angle + np.pi) % (2 * np.pi) - np.pi
        
        # Network input: ray distances + goal angle scaled to [-1, 1]
        inputs = np.append(rays, goal_angle / np.pi)
        turn, speed = self.think(inputs)

        self.angle += turn * 0.3
        move_speed = (speed + 1.0) * 0.1
        new_x = self.x + np.cos(self.angle) * move_speed
        new_y = self.y + np.sin(self.angle) * move_speed

        # Check wall collision
        if maze.is_wall(new_x, new_y):
            self.alive = False
        else:
            old_cell = (int(self.x), int(self.y))
            new_cell = (int(new_x), int(new_y))
            
            # Punish lazy agents that stay in the same cell too long
            if old_cell == new_cell:
                self.idle_steps += 1
                if self.idle_steps > 20:
                    self.alive = False
                    return
            else:
                self.idle_steps = 0

            self.x = new_x
            self.y = new_y
            self.steps += 1
            self.visited_cells.add(new_cell)

            if np.hypot(maze.goal[0] - self.x, maze.goal[1] - self.y) < 0.6:
                self.reached_goal = True