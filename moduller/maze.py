import numpy as np

class Maze:
    def __init__(self):
        self.grid = np.array([ 
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1, 0, 0, 0, 0, 1], #start
            [1, 1, 1, 0, 0, 0, 1, 1, 0, 1],
            [1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
            [1, 0, 0, 0, 1, 1, 1, 1, 0, 1], #fake exit where the left
            [1, 1, 1, 1, 1, 1, 1, 0, 0, 1],
            [1, 1, 1, 1, 1, 1, 1, 0, 1, 1],
            [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
            [1, 0, 1, 1, 1, 1, 1, 1, 0, 1], #second fake exit
            [1, 1, 1, 1, 1, 1, 1, 1, 0, 1]  #exit
        ])
        self.start = (1.5, 1.5)
        self.goal = (8.5, 9.5)

    def is_wall(self, x, y):
        if x < 0 or x >= 10 or y < 0 or y >= 10:
            return True
        if self.grid[int(y), int(x)] == 1:
            return True
        return False

    def cast_rays(self, x, y, angle):   
        angles = [-60, -30, 0, 30, 60]  #for calculating the distances (ajanın önünden 5 farklı açıyla ışınlar gönderiyoruz, duvarlara olan mesafeyi ölçüyor. sinir ağı işlemesi için 0 ile 1 arasına sıkıştırarak döndürüyoruz)
        distances = []
        for a in angles:
            ray_angle = angle + np.radians(a)
            dist = 0.0
            while dist < 10.0:
                dist += 0.1
                rx = x + np.cos(ray_angle) * dist
                ry = y + np.sin(ray_angle) * dist
                if self.is_wall(rx, ry):
                    break
            distances.append(dist / 10.0)
        return np.array(distances)