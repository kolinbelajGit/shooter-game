
from pygame import *
from random import randint

init()
font.init()
mixer.init()

WIN_WIDTH = 700
WIN_HEIGHT = 500

window = display.set_mode((WIN_WIDTH, WIN_HEIGHT))
display.set_caption("SHOOTER")

background = transform.scale(
    image.load("spacebackground.jpg"),
    (WIN_WIDTH, WIN_HEIGHT)
)

font_big = font.SysFont("Arial", 80)
font_small = font.SysFont("Arial", 36)

win_text = font_big.render("YOU WIN!", True, (255, 255, 255))
lose_text = font_big.render("GAME OVER!", True, (255, 0, 0))
life_lost_text = font_big.render("LIFE LOST!", True, (255, 255, 0))

mixer.music.load("space.mp3")
mixer.music.play(-1)

blast = mixer.Sound("blast.mp3")

score = 0
goal = 10
life = 3
missed = 0

game_over = False
game_win = False


class GameSprite(sprite.Sprite):
    def __init__(self, image_file, x, y, speed, width, height):
        super().__init__()

        self.image = transform.scale(
            image.load(image_file),
            (width, height)
        )

        self.speed = speed
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))


class Player(GameSprite):
    def update(self):
        keys = key.get_pressed()

        if keys[K_a] and self.rect.x > 5:
            self.rect.x -= self.speed

        if keys[K_d] and self.rect.x < WIN_WIDTH - self.rect.width - 5:
            self.rect.x += self.speed

    def fire(self):
        bullet = Bullet(
            "bullet-removebg-preview.png",
            self.rect.centerx,
            self.rect.top,
            15,
            15,
            20
        )
        bullets.add(bullet)


class Enemy(GameSprite):
    def update(self):
        global missed

        self.rect.y += self.speed

        if self.rect.y > WIN_HEIGHT:
            self.rect.y = -50
            self.rect.x = randint(50, WIN_WIDTH - 100)

            missed += 1

            if missed >= 3:
                lose_life()


class Bullet(GameSprite):
    def update(self):
        self.rect.y -= self.speed

        if self.rect.bottom < 0:
            self.kill()


def create_enemy():
    return Enemy(
        "this.png",
        randint(50, WIN_WIDTH - 100),
        -50,
        randint(1, 5),
        80,
        80
    )


def reset_enemies():
    for enemy in monsters:
        enemy.rect.y = -50
        enemy.rect.x = randint(50, WIN_WIDTH - 100)
        enemy.speed = randint(1, 5)


def lose_life():
    global life
    global missed
    global game_over

    life -= 1
    missed = 0

    window.blit(background, (0, 0))
    window.blit(life_lost_text, (120, 200))
    display.update()

    time.delay(3000)

    reset_enemies()

    if life <= 0:
        game_over = True


ship = Player(
    "shipping.png",
    300,
    430,
    5,
    67,
    70
)

monsters = sprite.Group()
bullets = sprite.Group()

for i in range(5):
    monsters.add(create_enemy())

clock = time.Clock()
FPS = 60

running = True

while running:

    for e in event.get():

        if e.type == QUIT:
            running = False

        if e.type == KEYDOWN:
            if e.key == K_SPACE and not game_over and not game_win:
                blast.play()
                ship.fire()

    if not game_over and not game_win:

        ship.update()
        monsters.update()
        bullets.update()

        hits = sprite.spritecollide(
            ship,
            monsters,
            True
        )

        if hits:
            lose_life()

            for i in range(len(hits)):
                monsters.add(create_enemy())

        destroyed = sprite.groupcollide(
            monsters,
            bullets,
            True,
            True
        )

        for hit in destroyed:
            score += 1
            monsters.add(create_enemy())

        if score >= goal:
            game_win = True

        window.blit(background, (0, 0))

        ship.reset()
        monsters.draw(window)
        bullets.draw(window)

        score_text = font_small.render(
            "Score: " + str(score),
            True,
            (0, 255, 255)
        )

        missed_text = font_small.render(
            "Missed: " + str(missed),
            True,
            (255, 255, 255)
        )

        life_text = font_small.render(
            "Life: " + str(life),
            True,
            (0, 255, 255)
        )

        window.blit(score_text, (10, 20))
        window.blit(missed_text, (10, 60))
        window.blit(life_text, (560, 20))

    elif game_win:

        window.blit(background, (0, 0))
        window.blit(win_text, (180, 200))

    elif game_over:

        window.blit(background, (0, 0))
        window.blit(lose_text, (100, 200))

    display.update()
    clock.tick(FPS)

quit()
