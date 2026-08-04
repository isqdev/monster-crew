import random

import pygame

from constants.paths import Audio
from core.GameWorld import GameWorld

""""
Classe responsável por fazer a inicialização das bibliotecas, menus, GameWorld,
e é responsável também por fazer o main loop do jogo. No main loop, os eventos
são capturados e redirecionados para o GameWorld ativo, e é também feito o controle dos fps,
e redirecionamento da execução para o GameWorld.

Com um desenvolvimento mais avançado, com o jogo contendo menus, a GameManager é responsável por manter
o estado do jogo, se está em um menu, ou no mundo do jogo, etc.
"""

class GameManager:
    MUSIC_END_EVENT = pygame.USEREVENT + 1

    def __init__(self, width=1280, height=720, title="Monster Crew"):
        pygame.init()
        pygame.mixer.init()
        self.width = width
        self.height = height

        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)

        self.clock = pygame.time.Clock()
        self.delta_time = 0

        self.soundtrack_queue = Audio.soundtrack_files()
        self.soundtrack_random = random.SystemRandom()
        self.soundtrack_random.shuffle(self.soundtrack_queue)
        self.current_track_index = 0
        pygame.mixer.music.set_endevent(GameManager.MUSIC_END_EVENT)
        pygame.mixer.music.set_volume(0.38)
        self.play_current_track()

        self.active_scene = GameWorld(
            width,
            height,
            next_track_callback=self.play_next_track,
            current_track_name_callback=self.get_current_track_name,
        )
        self.running = True

    def set_scene(self, scene):
        self.active_scene = scene

    def play_current_track(self):
        if not self.soundtrack_queue:
            return
        pygame.mixer.music.load(self.soundtrack_queue[self.current_track_index])
        pygame.mixer.music.play()

    def play_next_track(self):
        if not self.soundtrack_queue:
            return
        if self.current_track_index + 1 < len(self.soundtrack_queue):
            self.current_track_index += 1
        else:
            previous_track = self.soundtrack_queue[-1]
            self.soundtrack_random.shuffle(self.soundtrack_queue)
            if len(self.soundtrack_queue) > 1 and self.soundtrack_queue[0] == previous_track:
                self.soundtrack_queue[0], self.soundtrack_queue[1] = (
                    self.soundtrack_queue[1],
                    self.soundtrack_queue[0],
                )
            self.current_track_index = 0
        self.play_current_track()

    def get_current_track_name(self):
        if not self.soundtrack_queue:
            return "Sem trilha"
        return self.soundtrack_queue[self.current_track_index].stem

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == GameManager.MUSIC_END_EVENT:
                self.play_next_track()
            if self.active_scene:
                self.active_scene.handle_event(event)

    def render(self):
        if self.active_scene:
            self.active_scene.render(self.screen)
        pygame.display.flip()

    def update(self):
        self.delta_time = self.clock.tick(60) / 1000
        if self.active_scene:
            self.active_scene.update(self.delta_time)

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()

        pygame.mixer.music.stop()
        pygame.quit()


if __name__ == "__main__":
    game = GameManager()
    game.run()
