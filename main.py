import pygame
import numpy as np
from random import randint, choice
import asyncio

class game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("noodle factory")
        self.screen = pygame.display.set_mode((800, 400))
        self.clock = pygame.time.Clock()
        self.score_font = pygame.font.Font(r"font\Pixeltype.ttf", 40)
        self.text_font = pygame.font.Font(r"font\Pixeltype.ttf", 50)

        # start self.screen
        self.game_name = self.text_font.render("Pixel  Runner", False, (111, 196, 169))
        self.game_name_rect = self.game_name.get_rect(center=(400, 80))
        self.start_message = self.text_font.render("Press Space to start", False, (111, 196, 169))
        self.start_message_rect = self.start_message.get_rect(center=(400, 320))

        # end self.screen
        self.end_message = self.text_font.render("Game   Over!", False, "#11FF00FF")
        self.end_rect = self.end_message.get_rect(center=(400, 190))
        self.restart_message = self.text_font.render("press space to restart", False, "#0DFF00A4")
        self.restart_rect = self.restart_message.get_rect(center=(400, 240))
        self.final_surf = pygame.image.load(r'graphics/final.png').convert_alpha()
        self.final_rect = self.final_surf.get_rect(topleft=(0, 0))


        # playing self.screen
        self.logo_surf = self.score_font.render("Noodle   Factory", False, "Black")
        self.logo_rect = self.logo_surf.get_rect(center=(135, 40))
        self.sky_surf = pygame.image.load(r'graphics/Sky.png').convert_alpha()
        self.sky_rect = self.end_message.get_rect(topleft=(0, 0))
        self.sky_surf2 = pygame.image.load(r'graphics/Sky.png').convert_alpha()
        self.sky_rect2 = self.end_message.get_rect(topleft=(800, 0))
        self.ground_surf = pygame.image.load(r'graphics/ground.png').convert_alpha()
        self.ground_rect = self.end_message.get_rect(topleft=(0, 300))
        self.ground_surf2 = pygame.image.load(r'graphics/ground.png').convert_alpha()
        self.ground_rect2 = self.end_message.get_rect(topleft=(800, 300))

        # player
        player_1 = pygame.image.load(r'graphics\Player\player_walk_1.png').convert_alpha()
        player_2 = pygame.image.load(r'graphics\Player\player_walk_2.png').convert_alpha()
        self.player_walk = [player_1, player_2]
        self.player_index = 0
        self.player_jump = pygame.image.load(r'graphics\Player\jump.png').convert_alpha()
        self.player_surf = self.player_walk[self.player_index]

        self.player_rect = self.player_surf.get_rect(bottomleft=(80, 300))
        self.player_duck_surf = pygame.image.load(r'graphics\Player\duck.png').convert_alpha()
        self.player_duck_rect = self.player_duck_surf.get_rect(bottomleft=(80, 300))
        self.player_dead_surf = pygame.image.load(r"graphics\Player\player_dead.png").convert_alpha()
        self.player_dead_rect = self.player_dead_surf.get_rect()
        self.player_stand = pygame.image.load(r'graphics\Player\player_stand.png').convert_alpha()
        self.player_stand = pygame.transform.scale2x(self.player_stand)
        self.player_stand_rect = self.player_stand.get_rect(center=(400, 200))


        # self.jump initialize
        self.acceleration = 1
        self.cur_velocity = 0
        self.jump = False
        self.duck = False

        # score initialize
        self.highest_surf = self.score_font.render("HI 00000", False, "#7D7D7D")
        self.highest_rect = self.highest_surf.get_rect()
        self.start_score = 0
        self.highest_score = 0

        # Timer & obstacles
        self.snail_surf = pygame.image.load(r'graphics\snail\snail1.png').convert_alpha()
        self.fly_surf = pygame.image.load(r'graphics\Fly\Fly1.png').convert_alpha()
        self.time_choices = np.random.normal(1500, 200, 100)
        self.time_choices = np.clip(self.time_choices, 800, 2100)
        self.obstacle_timer = pygame.USEREVENT + 1
        pygame.time.set_timer(self.obstacle_timer, 3000)
        self.acceleration_choices = np.random.normal(0.5, 0.4, 100)
        self.acceleration_choices = np.clip(self.acceleration_choices, 0, 1)
        self.obstacle_speed = 7
        self.set_obstacle = False
        self.obstacle_list = []

        self.frame = 0
        self.initial_frame = 0
        self.game_active = False
        self.animation = False
        self.animation_length = 30
        self.time_count = 0

    def calculate_move(self, cur: tuple, target: tuple, angle: int, frames: int):
        add_x = (target[0] - cur[0]) // frames
        add_y = (target[1] - cur[1]) // frames
        add_angle = angle // frames
        return add_x, add_y, add_angle

    def display_score(self, current_score, blip=False):
        if blip:
            blip_count = current_score % 100
            time_list = list(str(current_score - blip_count))
            displayed = ["0" for i in range(5 - len(time_list))] + time_list
            score_surf = self.score_font.render("".join(displayed), False, "#7D7D7D")
            score_rect = score_surf.get_rect(center=(735, 40))
            if 0 <= blip_count < 3 or 6 <= blip_count < 9 or 12 <= blip_count < 15 or 18 <= blip_count < 21:
                self.screen.blit(score_surf, score_rect)
        else:
            time_list = list(str(current_score))
            displayed = ["0" for i in range(5 - len(time_list))] + time_list
            score_surf = self.score_font.render("".join(displayed), False, "#7D7D7D")
            score_rect = score_surf.get_rect(center=(735, 40))
            self.screen.blit(score_surf, score_rect)

    def generate_obstacle(self):
        if self.set_obstacle:
            is_snail = randint(0, 1)
            if is_snail: obstacle_rect = self.snail_surf.get_rect()
            else: obstacle_rect = self.fly_surf.get_rect()
            obstacle_rect = (self.snail_surf if is_snail else self.fly_surf).get_rect(bottomleft=((800, 300) if is_snail else ((800, 227) if randint(0, 1) else (800, 190))))
            self.obstacle_list.append((obstacle_rect, is_snail))
        self.set_obstacle = False
        if self.obstacle_list:
            self.obstacle_list = [obstacle for obstacle in self.obstacle_list if obstacle[0].right >= 0]
            for obstacle_rect, is_snail in self.obstacle_list:
                obstacle_rect.left -= self.obstacle_speed
                if (self.player_rect if (not self.duck or self.player_rect.bottom != 300) else self.player_duck_rect).colliderect(obstacle_rect):
                    self.game_active = False

                self.screen.blit((self.snail_surf if is_snail else self.fly_surf), obstacle_rect)
            
    def player_animation(self):
        if self.player_rect.bottom < 300:
            self.player_surf = self.player_jump
        else:
            self.player_index += 0.1
            if self.player_index >= len(self.player_walk):
                self.player_index = 0
            self.player_surf = self.player_walk[int(self.player_index)]

    
    async def main(self):
        # global self.player_walk, self.player_surf, self.acceleration, self.cur_velocity, self.jump, self.duck, self.start_score, self.highest_score, self.obstacle_speed, self.set_obstacle, self.obstacle_list, self.time_choices, self.obstacle_timer, self.acceleration_choices, self.frame, initial_self.frame, self.game_active, animation, self.animation_length, self.time_count, self.highest_rect, self.game_name, self.game_name_rect, self.start_message, self.start_message_rect
        while True:

            # event loop
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if self.game_active:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_SPACE:
                            self.jump = True
                        if event.key == pygame.K_DOWN:
                            self.duck = True
                    if event.type == pygame.KEYUP:
                        if event.key == pygame.K_DOWN:
                            self.duck = False
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if self.player_rect.collidepoint(event.pos): 
                            self.jump = True
                    if event.type == self.obstacle_timer:
                        self.set_obstacle = True
                        pygame.time.set_timer(self.obstacle_timer, int(choice(self.time_choices)))
                else:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.animation:
                        self.player_rect.bottom = 300
                        self.game_active = True
                        self.duck = False
                        self.start_score = pygame.time.get_ticks()

            self.frame += 1
            if self.game_active:
                
                final_frame = self.frame
                current_score = (pygame.time.get_ticks() - self.start_score) // 100
                

                # background speed
                frame_check = (self.frame - self.initial_frame) > 10 and current_score
                if current_score % 200 == 0 and frame_check:
                    self.acceleration_choices = np.random.normal(0.5 - 0.03 * (current_score // 200), 0.4 - 0.03 * (current_score // 200), 100)
                    self.acceleration_choices = np.clip(self.acceleration_choices, 0, 1)
                if current_score % 100 == 0 and frame_check:
                    self.initial_frame = self.frame
                    bg_acceleration = round(choice(self.acceleration_choices)) # 1 or 0
                    self.obstacle_speed += bg_acceleration
                    print(self.obstacle_speed)

                    if bg_acceleration:
                        self.time_count += 1
                        self.time_choices = np.random.normal(1500 - 10 * self.time_count, 100, 100)
                        self.time_choices = np.clip(self.acceleration_choices, 800, 2100)
                        print(1500 - 10 * self.time_count)


                # background logic
                self.sky_rect.x -= 1
                self.ground_rect.x -= self.obstacle_speed
                self.sky_rect2.x -= 1
                self.ground_rect2.x -= self.obstacle_speed
                if self.ground_rect.left <= -800:
                    self.ground_rect.left = 800
                if self.sky_rect.left <= -800:
                    self.sky_rect.left = 800
                if self.ground_rect2.left <= -800:
                    self.ground_rect2.left = 800
                if self.sky_rect2.left <= -800:
                    self.sky_rect2.left = 800
                self.screen.blit(self.sky_surf, self.sky_rect)
                self.screen.blit(self.ground_surf, self.ground_rect)
                self.screen.blit(self.sky_surf2, self.sky_rect2)
                self.screen.blit(self.ground_surf2, self.ground_rect2)

                #logo
                pygame.draw.rect(self.screen, "#82DCEC", self.logo_rect)
                self.screen.blit(self.logo_surf, self.logo_rect)
                
                #score
                if current_score % 100 <= 21 and current_score >= 100:
                    self.display_score(current_score, blip=True)
                else:
                    self.display_score(current_score)
                self.highest_rect.center = (635, 40)
                self.screen.blit(self.highest_surf, self.highest_rect)

                # self.jump logic
                if self.jump and self.player_rect.bottom == 300: 
                    self.cur_velocity = -18
                self.player_rect.bottom += self.cur_velocity
                if self.player_rect.bottom < 300: 
                    self.cur_velocity += self.acceleration
                elif self.player_rect.bottom >= 300: 
                    self.player_rect.bottom = 300
                    self.cur_velocity = 0
                self.jump = False

                # player
                
                if self.duck and self.player_rect.bottom < 300:
                    self.cur_velocity += 3
                    self.screen.blit(self.player_surf, self.player_rect)
                elif self.duck: 
                    self.screen.blit(self.player_duck_surf, self.player_duck_rect)
                else: 
                    self.player_animation()
                    self.screen.blit(self.player_surf, self.player_rect)

                # obstacle generator
                self.generate_obstacle()

            else:
                if self.start_score == 0:
                    self.screen.fill((94, 129, 162))
                    self.screen.blit(self.player_stand, self.player_stand_rect)
                    self.screen.blit(self.game_name, self.game_name_rect)
                    self.screen.blit(self.start_message, self.start_message_rect)
                else:
                    if self.frame - final_frame == 1:

                        self.obstacle_list = []
                        self.obstacle_speed = 7
                        self.time_count = 0

                        if current_score > self.highest_score: self.highest_score = current_score

                        highest_list = list(str(self.highest_score))
                        displayed_highest = ["0" for i in range(5 - len(highest_list))] + highest_list
                        self.highest_surf = self.score_font.render("HI " + "".join(displayed_highest), False, "#7D7D7D")        
                        self.highest_rect = self.highest_surf.get_rect()

                        cur_list = list(str(current_score))
                        displayed_cur = ["0" for i in range(5 - len(cur_list))] + cur_list

                        end_highest_surf = self.text_font.render(f"Highest: {"".join(displayed_highest)}     Last try: {"".join(displayed_cur)}", False, "#0DFF00A4")
                        end_highest_rect = end_highest_surf.get_rect(center=(400, 100))

                        add_x, add_y, add_angle = self.calculate_move(cur=self.player_rect.center, target=(400, 230), angle=270, frames=self.animation_length)
                    elif self.frame - final_frame <= 60:
                        self.animation = True
                        self.player_dead_rect.center = self.player_rect.center
                        self.screen.blit(self.player_dead_surf, self.player_dead_rect) 
                    elif self.frame - final_frame <= 90:
                        self.player_dead_rect.x += add_x
                        self.player_dead_rect.y += add_y
                        self.screen.blit(self.sky_surf, self.sky_rect)
                        self.screen.blit(self.sky_surf2, self.sky_rect2)
                        self.screen.blit(self.ground_surf, self.ground_rect)
                        self.screen.blit(self.ground_surf2, self.ground_rect2)
                        self.screen.blit(self.player_dead_surf, self.player_dead_rect)
                    elif self.frame - final_frame <= 120:
                        self.screen.blit(self.player_dead_surf, self.player_dead_rect)
                    elif self.frame - final_frame <= 150:
                        self.player_dead_surf = pygame.transform.rotozoom(self.player_dead_surf, angle=0, scale=1.1)
                        self.player_dead_rect = self.player_dead_surf.get_rect() 
                        self.player_dead_rect.center = (400, 230)
                        self.screen.blit(self.player_dead_surf, self.player_dead_rect)
                    else:
                        self.animation = False
                        self.screen.blit(self.final_surf, self.final_rect)
                        self.screen.blit(self.end_message, self.end_rect)
                        self.screen.blit(self.restart_message, self.restart_rect)
                        self.screen.blit(end_highest_surf, end_highest_rect)
                        self.player_dead_surf = pygame.image.load(r"graphics\Player\player_dead.png").convert_alpha()
                        self.player_dead_rect = self.player_dead_surf.get_rect()


            pygame.display.update()
            self.clock.tick(60)
            await asyncio.sleep(0)


asyncio.run(game().main())