import pygame, random
from spaceship import Spaceship
from obstacle import Obstacle
from obstacle import grid
from alien import Alien
from laser import Laser
from alien import MysteryShip
from explosion import Explosion

class Game:
	def __init__(self, screen_width, screen_height, offset):
		self.screen_width = screen_width
		self.screen_height = screen_height
		self.offset = offset
		self.spaceship_group = pygame.sprite.GroupSingle()
		self.spaceship_group.add(Spaceship(self.screen_width, self.screen_height, self.offset))
		self.obstacles = self.create_obstacles()
		self.aliens_group = pygame.sprite.Group()
		self.wave = 0
		self.alien_start_y = 110
		self.create_aliens()
		self.aliens_direction = 1
		self.alien_lasers_group = pygame.sprite.Group()
		self.mystery_ship_group = pygame.sprite.GroupSingle()
		self.explosions_group = pygame.sprite.Group()
		self.lives = 3
		self.freeze = False
		self.freeze_start_time = 0
		self.freeze_duration = 1000
		self.spaceship_visible = True
		self.run = True
		self.score = 0
		self.highscore = 0
		self.alien_explosion_sound = pygame.mixer.Sound("Sounds/alien_explosion.ogg")
		self.ship_explosion_sound = pygame.mixer.Sound("Sounds/ship_explosion.ogg")
		self.load_highscore()
		self.shots_fired = 0
		self.game_over_state = False

	def create_obstacles(self):
		obstacle_width = len(grid[0]) * 3
		gap = (self.screen_width + self.offset - (4 * obstacle_width))/5
		obstacles = []
		for i in range(4):
			offset_x = (i + 1) * gap + i * obstacle_width
			obstacle = Obstacle(offset_x, self.screen_height - 100)
			obstacles.append(obstacle)
		return obstacles

	def create_aliens(self):
		for row in range(5):
			for column in range(11):
				x = 75 + column * 55
				y = self.alien_start_y + row * 55

				if row == 0:
					alien_type = 3
				elif row in (1,2):
					alien_type = 2
				else:
					alien_type = 1

				alien = Alien(alien_type, x + self.offset/2, y)
				self.aliens_group.add(alien)

	def move_aliens(self):
		self.aliens_group.update(self.aliens_direction)

		alien_sprites = self.aliens_group.sprites()
		for alien in alien_sprites:
			if alien.rect.right >= self.screen_width + self.offset/2:
				self.aliens_direction = -1
				self.alien_move_down(2)
			elif alien.rect.left <= self.offset/2:
				self.aliens_direction = 1
				self.alien_move_down(2)

	def alien_move_down(self, distance):
		if self.aliens_group:
			for alien in self.aliens_group.sprites():
				alien.rect.y += distance

	def alien_shoot_laser(self):
		if self.aliens_group.sprites():
			front_aliens = {}

			for alien in self.aliens_group.sprites():
				column = round(alien.rect.x / 55)

				if column not in front_aliens:
					front_aliens[column] = alien
				elif alien.rect.y > front_aliens[column].rect.y:
					front_aliens[column] = alien

			random_alien = random.choice(list(front_aliens.values()))
			laser_sprite = Laser(random_alien.rect.center, -6, self.screen_height)
			self.alien_lasers_group.add(laser_sprite)

	def create_mystery_ship(self):
		self.mystery_ship_group.add(MysteryShip(self.screen_width, self.offset))

	def check_for_collisions(self):
		if self.spaceship_group.sprite.lasers_group:
			for laser_sprite in self.spaceship_group.sprite.lasers_group:

				alien_lasers_hit = pygame.sprite.spritecollide(
					laser_sprite,
					self.alien_lasers_group,
					True
				)

				if alien_lasers_hit:
					laser_sprite.kill()
					continue
					
				aliens_hit = pygame.sprite.spritecollide(laser_sprite, self.aliens_group, True)

				if aliens_hit:
					self.alien_explosion_sound.play()

					for alien in aliens_hit:
						self.score += alien.type * 10

						explosion = Explosion(alien.rect.center, (255, 255, 255), size=4)
						self.explosions_group.add(explosion)

						self.check_for_highscore()

					laser_sprite.kill()

				if pygame.sprite.spritecollide(laser_sprite, self.mystery_ship_group, True):
					self.score += self.get_mystery_ship_score()
					self.alien_explosion_sound.play()
					self.check_for_highscore()
					laser_sprite.kill()

				for obstacle in self.obstacles:
					if pygame.sprite.spritecollide(laser_sprite, obstacle.blocks_group, True):
						laser_sprite.kill()

		if self.alien_lasers_group:
			for laser_sprite in self.alien_lasers_group:
				if self.spaceship_visible and pygame.sprite.spritecollide(laser_sprite, self.spaceship_group, False):
					laser_sprite.kill()
					self.hit_spaceship()

				for obstacle in self.obstacles:
					if pygame.sprite.spritecollide(laser_sprite, obstacle.blocks_group, True):
						laser_sprite.kill()

		if self.aliens_group:
			for alien in self.aliens_group:
				for obstacle in self.obstacles:
					pygame.sprite.spritecollide(alien, obstacle.blocks_group, True)

				if self.spaceship_visible and pygame.sprite.spritecollide(alien, self.spaceship_group, False):
					self.game_over()

		if len(self.aliens_group) == 0:
			self.start_next_wave()

	def game_over(self):
		self.run = False
		self.game_over_state = True

	def reset(self):
		self.run = True
		self.game_over_state = False
		self.lives = 3
		self.wave = 0
		self.alien_start_y = 110
		self.freeze = False
		self.spaceship_visible = True
		self.freeze_start_time = 0
		self.spaceship_group.sprite.reset()
		self.aliens_group.empty()
		self.alien_lasers_group.empty()
		self.create_aliens()
		self.mystery_ship_group.empty()
		self.explosions_group.empty()
		self.obstacles = self.create_obstacles()
		self.score = 0

	def check_for_highscore(self):
		if self.score > self.highscore:
			self.highscore = self.score

			with open("highscore.txt", "w") as file:
				file.write(str(self.highscore))

	def load_highscore(self):
		try:
			with open("highscore.txt", "r") as file:
				self.highscore = int(file.read())
		except FileNotFoundError:
			self.highscore = 0

	def hit_spaceship(self):
		if self.freeze:
			return

		self.lives -= 1
		self.ship_explosion_sound.play()
		self.ship_explosion_sound.set_volume(0.15)
		explosion = Explosion(self.spaceship_group.sprite.rect.center, (0, 255, 0), size=5)
		self.explosions_group.add(explosion)
		self.spaceship_visible = False
		self.freeze = True
		self.freeze_start_time = pygame.time.get_ticks()

		self.alien_lasers_group.empty()
		self.spaceship_group.sprite.lasers_group.empty()

		if self.lives == 0:
			self.game_over()


	def update_freeze(self):
		if self.freeze:
			current_time = pygame.time.get_ticks()

			if current_time - self.freeze_start_time >= self.freeze_duration:
				self.freeze = False

				if self.lives > 0:
					self.spaceship_visible = True
					self.spaceship_group.sprite.reset()

	def get_mystery_ship_score(self):
		shots = self.spaceship_group.sprite.shots_fired

		if shots < 23:
			if shots % 15 == 8:
				return 300
		else:
			if (shots - 23) % 15 == 0:
				return 300

		return random.choice([50, 100, 150])
	
	def start_next_wave(self):
		self.wave += 1
		self.alien_start_y = 110 + self.wave * 30

		if self.alien_start_y > 260:
			self.alien_start_y = 260

		self.aliens_direction = 1
		self.alien_lasers_group.empty()
		self.mystery_ship_group.empty()
		self.spaceship_group.sprite.lasers_group.empty()
		self.obstacles = self.create_obstacles()
		self.create_aliens()
		self.explosions_group.empty()