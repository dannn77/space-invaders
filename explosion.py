import pygame

class Explosion(pygame.sprite.Sprite):
    def __init__(self, position, color, size=4):
        super().__init__()

        self.frames = []
        self.frame_index = 0
        self.animation_speed = 80
        self.last_update = pygame.time.get_ticks()

        patterns = [
            [(0, -1), (-1, 0), (1, 0), (0, 1)],
            [(0, -2), (-2, 0), (2, 0), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)],
            [(0, -3), (-3, 0), (3, 0), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)],
            [(-3, -3), (3, -3), (-3, 3), (3, 3)]
        ]

        for pattern in patterns:
            surface = pygame.Surface((50, 50), pygame.SRCALPHA)

            for x, y in pattern:
                pygame.draw.rect(
                    surface,
                    color,
                    (25 + x * size, 25 + y * size, size, size)
                )

            self.frames.append(surface)

        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=position)

    def update(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.last_update >= self.animation_speed:
            self.last_update = current_time
            self.frame_index += 1

            if self.frame_index >= len(self.frames):
                self.kill()
            else:
                self.image = self.frames[self.frame_index]