import pygame
# import numpy as np
from random import randint, choice
import asyncio

def calculate_move(cur: tuple, target: tuple, angle: int, frames: int):
    add_x = (target[0] - cur[0]) // frames
    add_y = (target[1] - cur[1]) // frames
    add_angle = angle // frames
    return add_x, add_y, add_angle

def display_score(current_score, blip=False):
    if blip:
        blip_count = current_score % 100
        time_list = list(str(current_score - blip_count))
        displayed = ["0" for i in range(5 - len(time_list))] + time_list
        score_surf = score_font.render("".join(displayed), False, "#7D7D7D")
        score_rect = score_surf.get_rect(center=(735, 40))
        if 0 <= blip_count < 3 or 6 <= blip_count < 9 or 12 <= blip_count < 15 or 18 <= blip_count < 21:
            screen.blit(score_surf, score_rect)
    else:
        time_list = list(str(current_score))
        displayed = ["0" for i in range(5 - len(time_list))] + time_list
        score_surf = score_font.render("".join(displayed), False, "#7D7D7D")
        score_rect = score_surf.get_rect(center=(735, 40))
        screen.blit(score_surf, score_rect)

def generate_obstacle(obstacle_list):
    global set_obstacle, obstacle_speed, game_active
    if set_obstacle:
        is_snail = randint(0, 1)
        if is_snail: obstacle_rect = snail_surf.get_rect()
        else: obstacle_rect = fly_surf.get_rect()
        obstacle_rect = (snail_surf if is_snail else fly_surf).get_rect(bottomleft=((800, 300) if is_snail else ((800, 227) if randint(0, 1) else (800, 190))))
        obstacle_list.append((obstacle_rect, is_snail))
    set_obstacle = False
    if obstacle_list:
        obstacle_list = [obstacle for obstacle in obstacle_list if obstacle[0].right >= 0]
        for obstacle_rect, is_snail in obstacle_list:
            obstacle_rect.left -= obstacle_speed
            if (player_rect if (not duck or player_rect.bottom != 300) else player_duck_rect).colliderect(obstacle_rect):
                game_active = False

            screen.blit((snail_surf if is_snail else fly_surf), obstacle_rect)
        
def player_animation():
    global player_index, player_surf
    if player_rect.bottom < 300:
        player_surf = player_jump
    else:
        player_index += 0.1
        if player_index >= len(player_walk):
            player_index = 0
        player_surf = player_walk[int(player_index)]

async def main():

    global score_font, screen, snail_surf, fly_surf, player_rect, duck, player_duck_rect, player_jump, player_walk, player_index, player_surf, obstacle_speed, set_obstacle, game_active
    pygame.init()
    pygame.display.set_caption("noodle factory")
    screen = pygame.display.set_mode((800, 400))
    clock = pygame.time.Clock()
    score_font = pygame.font.Font(r"font/Pixeltype.ttf", 40)
    text_font = pygame.font.Font(r"font/Pixeltype.ttf", 50)

    # start screen
    game_name = text_font.render("Pixel  Runner", False, (111, 196, 169))
    game_name_rect = game_name.get_rect(center=(400, 80))
    start_message = text_font.render("Press Space to start", False, (111, 196, 169))
    start_message_rect = start_message.get_rect(center=(400, 320))

    # end screen
    end_message = text_font.render("Game   Over!", False, "#11FF00FF")
    end_rect = end_message.get_rect(center=(400, 190))
    restart_message = text_font.render("press space to restart", False, "#0DFF00A4")
    restart_rect = restart_message.get_rect(center=(400, 240))
    final_surf = pygame.image.load('graphics/final.png').convert_alpha()
    final_rect = final_surf.get_rect(topleft=(0, 0))


    # playing screen
    logo_surf = score_font.render("Noodle   Factory", False, "Black")
    logo_rect = logo_surf.get_rect(center=(135, 40))
    sky_surf = pygame.image.load('graphics/Sky.png').convert_alpha()
    sky_rect = end_message.get_rect(topleft=(0, 0))
    sky_surf2 = pygame.image.load('graphics/Sky.png').convert_alpha()
    sky_rect2 = end_message.get_rect(topleft=(800, 0))
    ground_surf = pygame.image.load('graphics/ground.png').convert_alpha()
    ground_rect = end_message.get_rect(topleft=(0, 300))
    ground_surf2 = pygame.image.load('graphics/ground.png').convert_alpha()
    ground_rect2 = end_message.get_rect(topleft=(800, 300))

    # player
    player_1 = pygame.image.load('graphics/Player/player_walk_1.png').convert_alpha()
    player_2 = pygame.image.load('graphics/Player/player_walk_2.png').convert_alpha()
    player_walk = [player_1, player_2]
    player_index = 0
    player_jump = pygame.image.load('graphics/Player/jump.png').convert_alpha()
    player_surf = player_walk[player_index]

    player_rect = player_surf.get_rect(bottomleft=(80, 300))
    player_duck_surf = pygame.image.load('graphics/Player/duck.png').convert_alpha()
    player_duck_rect = player_duck_surf.get_rect(bottomleft=(80, 300))
    player_dead_surf = pygame.image.load(r"graphics/Player/player_dead.png").convert_alpha()
    player_dead_rect = player_dead_surf.get_rect()
    player_stand = pygame.image.load('graphics/Player/player_stand.png').convert_alpha()
    player_stand = pygame.transform.scale2x(player_stand)
    player_stand_rect = player_stand.get_rect(center=(400, 200))


    # jump initialize
    acceleration = 1
    cur_velocity = 0
    jump = False
    duck = False

    # score initialize
    highest_surf = score_font.render("HI 00000", False, "#7D7D7D")
    highest_rect = highest_surf.get_rect()
    start_score = 0
    highest_score = 0

    # Timer & obstacles
    snail_surf = pygame.image.load('graphics/snail/snail1.png').convert_alpha()
    fly_surf = pygame.image.load('graphics/Fly/Fly1.png').convert_alpha()
    # time_choices = np.random.normal(1500, 200, 100)
    # time_choices = np.clip(time_choices, 800, 2100)
    time_choices = [1300, 1400, 1500, 1600, 1700]
    # obstacle_timer = pygame.USEREVENT + 1
    # pygame.time.set_timer(obstacle_timer, 3000)
    # acceleration_choices = np.random.normal(0.5, 0.4, 100)
    # acceleration_choices = np.clip(acceleration_choices, 0, 1)
    acceleration_choices = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    obstacle_speed = 7
    set_obstacle = False
    obstacle_list = []

    frame = 0
    initial_frame = 0
    game_active = False
    animation = False
    animation_length = 30
    time_count = 0
    obstacle_time = 0

    

    while True:

        # event loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if game_active:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        jump = True
                    if event.key == pygame.K_DOWN:
                        duck = True
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_DOWN:
                        duck = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if player_rect.collidepoint(event.pos): 
                        jump = True
                # if event.type == obstacle_timer:
                #     set_obstacle = True
                    # pygame.time.set_timer(obstacle_timer, int(choice(time_choices)))
            else:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not animation:
                    player_rect.bottom = 300
                    game_active = True
                    duck = False
                    start_score = pygame.time.get_ticks()

        frame += 1
        time = frame * 16.67
        if time - obstacle_time >= choice(time_choices):
            set_obstacle = True
            obstacle_time = time
            

        if game_active:
            
            final_frame = frame
            current_score = (pygame.time.get_ticks() - start_score) // 100
            

            # background speed
            frame_check = (frame - initial_frame) > 10 and current_score
            if current_score % 200 == 0 and frame_check:
                acceleration_choices = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6] #np.random.normal(0.5 - 0.03 * (current_score // 200), 0.4 - 0.03 * (current_score // 200), 100)
                # acceleration_choices = np.clip(acceleration_choices, 0, 1)
            if current_score % 100 == 0 and frame_check:
                initial_frame = frame
                bg_acceleration = round(choice(acceleration_choices)) # 1 or 0
                obstacle_speed += bg_acceleration

                if bg_acceleration:
                    time_count += 1
                    # time_choices = np.random.normal(1500 - 10 * time_count, 100, 100)
                    # time_choices = np.clip(acceleration_choices, 800, 2100)
                    time_choices = [1500, 1300, 1400, 1600, 1700]

            # background logic
            sky_rect.x -= 1
            ground_rect.x -= obstacle_speed
            sky_rect2.x -= 1
            ground_rect2.x -= obstacle_speed
            if ground_rect.left <= -800:
                ground_rect.left = 800
            if sky_rect.left <= -800:
                sky_rect.left = 800
            if ground_rect2.left <= -800:
                ground_rect2.left = 800
            if sky_rect2.left <= -800:
                sky_rect2.left = 800
            screen.blit(sky_surf, sky_rect)
            screen.blit(ground_surf, ground_rect)
            screen.blit(sky_surf2, sky_rect2)
            screen.blit(ground_surf2, ground_rect2)

            #logo
            pygame.draw.rect(screen, "#82DCEC", logo_rect)
            screen.blit(logo_surf, logo_rect)
            
            #score
            if current_score % 100 <= 21 and current_score >= 100:
                display_score(current_score, blip=True)
            else:
                display_score(current_score)
            highest_rect.center = (635, 40)
            screen.blit(highest_surf, highest_rect)

            # jump logic
            if jump and player_rect.bottom == 300: 
                cur_velocity = -18
            player_rect.bottom += cur_velocity
            if player_rect.bottom < 300: 
                cur_velocity += acceleration
            elif player_rect.bottom >= 300: 
                player_rect.bottom = 300
                cur_velocity = 0
            jump = False

            # player
            
            if duck and player_rect.bottom < 300:
                cur_velocity += 3
                screen.blit(player_surf, player_rect)
            elif duck: 
                screen.blit(player_duck_surf, player_duck_rect)
            else: 
                player_animation()
                screen.blit(player_surf, player_rect)

            # obstacle generator
            generate_obstacle(obstacle_list)

        else:
            if start_score == 0:
                screen.fill((94, 129, 162))
                screen.blit(player_stand, player_stand_rect)
                screen.blit(game_name, game_name_rect)
                screen.blit(start_message, start_message_rect)
            else:
                if frame - final_frame == 1:

                    obstacle_list = []
                    obstacle_speed = 7
                    time_count = 0

                    if current_score > highest_score: highest_score = current_score

                    highest_list = list(str(highest_score))
                    displayed_highest = ["0" for i in range(5 - len(highest_list))] + highest_list
                    highest_surf = score_font.render("HI " + "".join(displayed_highest), False, "#7D7D7D")        
                    highest_rect = highest_surf.get_rect()

                    cur_list = list(str(current_score))
                    displayed_cur = ["0" for i in range(5 - len(cur_list))] + cur_list

                    end_highest_surf = text_font.render(f"Highest: {"".join(displayed_highest)}     Last try: {"".join(displayed_cur)}", False, "#0DFF00A4")
                    end_highest_rect = end_highest_surf.get_rect(center=(400, 100))

                    add_x, add_y, add_angle = calculate_move(cur=player_rect.center, target=(400, 230), angle=270, frames=animation_length)
                elif frame - final_frame <= 60:
                    animation = True
                    player_dead_rect.center = player_rect.center
                    screen.blit(player_dead_surf, player_dead_rect) 
                elif frame - final_frame <= 90:
                    player_dead_rect.x += add_x
                    player_dead_rect.y += add_y
                    screen.blit(sky_surf, sky_rect)
                    screen.blit(sky_surf2, sky_rect2)
                    screen.blit(ground_surf, ground_rect)
                    screen.blit(ground_surf2, ground_rect2)
                    screen.blit(player_dead_surf, player_dead_rect)
                elif frame - final_frame <= 120:
                    screen.blit(player_dead_surf, player_dead_rect)
                elif frame - final_frame <= 150:
                    player_dead_surf = pygame.transform.rotozoom(player_dead_surf, angle=0, scale=1.1)
                    player_dead_rect = player_dead_surf.get_rect() 
                    player_dead_rect.center = (400, 230)
                    screen.blit(player_dead_surf, player_dead_rect)
                else:
                    animation = False
                    screen.blit(final_surf, final_rect)
                    screen.blit(end_message, end_rect)
                    screen.blit(restart_message, restart_rect)
                    screen.blit(end_highest_surf, end_highest_rect)
                    player_dead_surf = pygame.image.load(r"graphics/Player/player_dead.png").convert_alpha()
                    player_dead_rect = player_dead_surf.get_rect()


        pygame.display.update()
        clock.tick(60)
        await asyncio.sleep(0)

asyncio.run(main())