import pygame, sys, random
from game import Game

pygame.init()

SCREEN_WIDTH = 750
SCREEN_HEIGHT = 700
OFFSET = 50

GREY = (29, 29, 27)
WHITE = (255, 255, 255)

font = pygame.font.Font("Font/monogram.ttf", 40)
game_over_surface = font.render("GAME OVER. PRESS SPACE TO PLAY AGAIN", False, WHITE)
score_text_surface = font.render("SCORE", False, WHITE)
highscore_text_surface = font.render("HIGH-SCORE", False, WHITE)

screen = pygame.display.set_mode((SCREEN_WIDTH + OFFSET, SCREEN_HEIGHT + 2*OFFSET))
pygame.display.set_caption("Python Space Invaders")

clock = pygame.time.Clock()

game = Game(SCREEN_WIDTH, SCREEN_HEIGHT, OFFSET)

SHOOT_LASER = pygame.USEREVENT
pygame.time.set_timer(SHOOT_LASER, 300)

MYSTERYSHIP = pygame.USEREVENT + 1
pygame.time.set_timer(MYSTERYSHIP, random.randint(4000,8000))

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == SHOOT_LASER and game.run:
            game.alien_shoot_laser()

        if event.type == MYSTERYSHIP and game.run:
            game.create_mystery_ship()
            pygame.time.set_timer(MYSTERYSHIP, random.randint(4000,8000))

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and game.run == False:
                game.reset()    

    if game.run:
        game.update_freeze()
        game.explosions_group.update()

        if not game.freeze:
            game.spaceship_group.update()
            game.move_aliens()
            game.alien_lasers_group.update()
            game.mystery_ship_group.update()
            game.check_for_collisions()

    screen.fill(GREY)

    pygame.draw.line(screen, WHITE, (25, 730), (775, 730), 3)

    x = 50
    for life in range(game.lives):
        screen.blit(game.spaceship_group.sprite.image, (x, 745))
        x += 50

    screen.blit(score_text_surface, (50, 15, 50, 50))
    formatted_score = str(game.score).zfill(5)
    score_surface = font.render(formatted_score, False, WHITE)
    screen.blit(score_surface, (50, 40, 50, 50))
    
    screen.blit(highscore_text_surface, (550, 15, 50, 50))
    formatted_highscore = str(game.highscore).zfill(5)
    highscore_surface = font.render(formatted_highscore, False, WHITE)
    screen.blit(highscore_surface, (625, 40, 50, 50))

    if game.run:
        if game.spaceship_visible:
            game.spaceship_group.draw(screen)

        game.spaceship_group.sprite.lasers_group.draw(screen)

        for obstacle in game.obstacles:
            obstacle.blocks_group.draw(screen)

        game.aliens_group.draw(screen)
        game.alien_lasers_group.draw(screen)
        game.mystery_ship_group.draw(screen)
        game.explosions_group.draw(screen)
    
    if not game.run:
        game_over_rect = game_over_surface.get_rect(
            center=((SCREEN_WIDTH + OFFSET)//2, (SCREEN_HEIGHT + 2*OFFSET)//2)
        )
        screen.blit(game_over_surface, game_over_rect)

    pygame.display.update()
    clock.tick(60)
