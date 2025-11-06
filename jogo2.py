import pygame, random
from button import Button

imagemNave = pygame.image.load('assets/images/game/nave.png')
imagemAsteroide = pygame.image.load('assets/images/game/asteroide.png')
imagemRaio = pygame.image.load('assets/images/game/raio.png')
imagemFundo = pygame.image.load('assets/images/game/fundo.png')
imagemFundoMenu = pygame.image.load('assets/images/menu/Background.png')
imagemPlayRectMenu = pygame.image.load('assets/images/menu/PlayRect.png')
imagemQuitRectMenu = pygame.image.load('assets/images/menu/QuitRect.png')


LARGURA_JANELA = 1000
ALTURA_JANELA = 600
print(LARGURA_JANELA, ALTURA_JANELA)

COR_TEXTO = (255, 255, 255)
QPS = 40
TAM_MINIMO = 50 
TAM_MAXIMO = 80
VEL_MINIMA = 1
VEL_MAXIMA = 8
ITERACOES = 20
VEL_JOGADOR = 5
#VEL_RAIO = (0, -15)
VEL_RAIO_MODULO = 15
CURRENT_CURSOR = None


LARGURA_NAVE = imagemNave.get_width()
ALTURA_NAVE = imagemNave.get_height()
DISTANCIA_BOCA_NAVE = int(max(LARGURA_NAVE, ALTURA_NAVE) * 0.6)

LARGURA_RAIO = imagemRaio.get_width()
ALTURA_RAIO = imagemRaio.get_height()

pygame.init()
janela = pygame.display.set_mode((LARGURA_JANELA, ALTURA_JANELA))
pygame.display.set_caption('Menu')


def get_font(size):
    return pygame.font.Font("assets/fonts/font.ttf", size)

def moverJogador(jogador, teclas, dim_janela):
    borda_esquerda = 0
    borda_superior = 0
    borda_direita = dim_janela[0]
    borda_inferior = dim_janela[1]
    if teclas['esquerda'] and jogador['objRect'].left > borda_esquerda:
        jogador['objRect'].x -= jogador['vel']
    if teclas['direita'] and jogador['objRect'].right < borda_direita:
        jogador['objRect'].x += jogador['vel']
    if teclas['cima'] and jogador['objRect'].top > borda_superior:
        jogador['objRect'].y -= jogador['vel']
    if teclas['baixo'] and jogador['objRect'].bottom < borda_inferior:
        jogador['objRect'].y += jogador['vel']
    if teclas['giro_horario']:
        jogador['angulo'] -= 10
    if teclas['giro_anti_horario']:
        jogador['angulo'] += 10
        
def moverElemento(elemento):
    elemento['objRect'].x += elemento['vel'][0]
    elemento['objRect'].y += elemento['vel'][1]

def criar_raio_alinhado(jogador):
    frente = pygame.math.Vector2(0, -1).rotate(-jogador['angulo'])
    start = pygame.math.Vector2(jogador['objRect'].center) + frente * DISTANCIA_BOCA_NAVE
    imagem_raio_rot = pygame.transform.rotate(imagemRaio, jogador['angulo'])
    raio_rect = imagem_raio_rot.get_rect(center=(start.x, start.y))
    raio = {
        'objRect': raio_rect,
        'imagem': imagem_raio_rot,
        'vel': (frente.x * VEL_RAIO_MODULO, frente.y * VEL_RAIO_MODULO),
        'angulo': jogador['angulo']
    }
    return raio

def terminar():
    pygame.quit()
    exit()

def aguardarEntrada():
    while True: 
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                terminar()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    terminar()
                return
        
def colocarTexto(texto, fonte, janela, x, y):
    objTexto = fonte.render(texto, True, COR_TEXTO)
    rectTexto = objTexto.get_rect()
    rectTexto.topleft = (x, y)
    janela.blit(objTexto, rectTexto)

def play():
    relogio = pygame.time.Clock()
    pygame.mouse.set_visible(False)
    imagemFundoRedim = pygame.transform.scale(imagemFundo, (LARGURA_JANELA, ALTURA_JANELA))

    fonte = pygame.font.Font(None, 48)

    #CONFIGURA SOM
    somFinal = pygame.mixer.Sound('assets/sounds/final.mp3')
    somRecorde = pygame.mixer.Sound('assets/sounds/recorde.mp3')
    somTiro = pygame.mixer.Sound('assets/sounds/tiro.mp3')
    pygame.mixer.music.load('assets/sounds/musica.mp3')

    # colocarTexto('Asteroids', fonte, janela, LARGURA_JANELA/5, ALTURA_JANELA/3)
    # colocarTexto('Pressione uma tecla para começar', fonte, janela, LARGURA_JANELA/20, ALTURA_JANELA/2)
    #pygame.display.update()
    #aguardarEntrada()

    recorde = 0

    while True:
        asteroides = []
        raios = []
        pontuacao = 0
        deve_continuar = True

        teclas = {}
        teclas['esquerda'] = teclas['direita'] = teclas['cima'] = teclas['baixo'] = teclas['giro_horario'] = teclas['giro_anti_horario'] = False
        contador = 0
        pygame.mixer.music.play(-1,0,0)
        
        posX = LARGURA_JANELA/2
        posY = ALTURA_JANELA - 50
        jogador = {
            'objRect': pygame.Rect(posX, posY, LARGURA_NAVE, ALTURA_NAVE),
            'imagem': imagemNave,
            'vel': VEL_JOGADOR,
            'mask': pygame.mask.from_surface(imagemNave),
            'angulo': 0
        }

        while deve_continuar:
            janela.fill("black")
            pontuacao += 1
            if pontuacao == recorde:
                somRecorde.play()

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    terminar()
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        deve_continuar = False
                    if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                        teclas['esquerda'] = True
                    if evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                        teclas['direita'] = True
                    if evento.key == pygame.K_UP or evento.key == pygame.K_w:
                        teclas['cima'] = True
                    if evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                        teclas['baixo'] = True
                    if evento.key == pygame.K_SPACE:
                        raios.append(criar_raio_alinhado(jogador))
                        somTiro.play()
                    if evento.key == pygame.K_q:
                        teclas['giro_anti_horario'] = True
                    if evento.key == pygame.K_e:
                        teclas['giro_horario'] = True
                        

                if evento.type == pygame.KEYUP:
                    if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                        teclas['esquerda'] = False
                    if evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                        teclas['direita'] = False
                    if evento.key == pygame.K_UP or evento.key == pygame.K_w:
                        teclas['cima'] = False
                    if evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                        teclas['baixo'] = False
                    if evento.key == pygame.K_q:
                        teclas['giro_anti_horario'] = False
                    if evento.key == pygame.K_e:
                        teclas['giro_horario'] = False
                
                if evento.type == pygame.MOUSEMOTION:
                    centroX_jogador = jogador['objRect'].centerx
                    centroY_jogador = jogador['objRect'].centery
                    jogador['objRect'].move_ip(evento.pos[0] - centroX_jogador, evento.pos[1] - centroY_jogador)

                if evento.type == pygame.MOUSEBUTTONDOWN:
                        raios.append(criar_raio_alinhado(jogador))
                        somTiro.play()
                
            janela.blit(imagemFundoRedim, (0, 0))

            colocarTexto(f"Pontuação: {str(pontuacao)}", fonte, janela, 10, 0)
            colocarTexto(f"Recorde: {str(recorde)}", fonte, janela, 10, 40)

            contador+=1
            if contador >= ITERACOES:
                contador = 0
                tamAsteroide = random.randint(TAM_MINIMO, TAM_MAXIMO)
                posX = random.randint(0, LARGURA_JANELA - tamAsteroide)
                posY = -tamAsteroide
                vel_x = random.randint(-1, 1)
                vel_y = random.randint(VEL_MINIMA, VEL_MAXIMA)

                imagem_redimensionada = pygame.transform.scale(imagemAsteroide, (tamAsteroide, tamAsteroide))
                asteroide_rect = pygame.Rect(posX, posY, tamAsteroide, tamAsteroide)
                asteroide = {
                    'objRect': asteroide_rect,
                    'imagem': imagem_redimensionada,
                    'vel': (vel_x, vel_y),
                    'mask': pygame.mask.from_surface(imagem_redimensionada)
                }
                asteroides.append(asteroide)

            for asteroide in asteroides:
                moverElemento(asteroide)
                janela.blit(asteroide['imagem'], asteroide['objRect'])

            for asteroide in asteroides[:]:
                topo_asteroide = asteroide['objRect'].top
                if topo_asteroide > ALTURA_JANELA:
                    asteroides.remove(asteroide)
            
            for raio in raios:
                moverElemento(raio)
                janela.blit(raio['imagem'], raio['objRect'])

            for raio in raios[:]:
                if (raio['objRect'].right < 0 or raio['objRect'].left > LARGURA_JANELA or raio['objRect'].bottom < 0 or raio['objRect'].top > ALTURA_JANELA):
                    raios.remove(raio)

            moverJogador(jogador, teclas, (LARGURA_JANELA, ALTURA_JANELA))
            imagem_rotacionada = pygame.transform.rotate(imagemNave, jogador['angulo'])
            rect_rotacionado = imagem_rotacionada.get_rect(center=jogador['objRect'].center)
            jogador['mask'] = pygame.mask.from_surface(imagem_rotacionada)
            jogador['objRect'] = rect_rotacionado
            janela.blit(imagem_rotacionada, rect_rotacionado)

            #janela.blit(jogador['imagem'], jogador['objRect'])

            for asteroide in asteroides[:]:
                #jogadorColidiu = jogador['objRect'].colliderect(asteroide['objRect'])
                offset = (asteroide['objRect'].x - jogador['objRect'].x, asteroide['objRect'].y - jogador['objRect'].y)
                jogadorColidiu = jogador['mask'].overlap(asteroide['mask'], offset)
                if jogadorColidiu:
                    if pontuacao > recorde:
                        recorde = pontuacao
                    deve_continuar = False
                for raio in raios[:]:
                    raioColidiu = raio['objRect'].colliderect(asteroide['objRect'])
                    if raioColidiu:
                        if raio in raios:
                            raios.remove(raio)
                        if asteroide in asteroides:
                            asteroides.remove(asteroide)
                        break
            
            pygame.display.update()
            relogio.tick(QPS)

        pygame.mixer.music.stop()
        somFinal.play()
        pygame.mouse.set_visible(False)
        fadeOut(janela, duracao_ms=500)
        fadeIn(janela, imagemFundoMenu, duracao_ms=500)
        gameOverBLink(janela, imagemFundoMenu, get_font)
        gameOverMenu()
        
        somFinal.stop()

def mainMenu():
    pygame.mouse.set_visible(True)
    while True:
        janela.blit(imagemFundoMenu, (0, 0))

        menuMousePos = pygame.mouse.get_pos()
        menuText = get_font(80).render("ASTEROIDS", True, "#b68f40")
        menuRect = menuText.get_rect(center=(500, 83))

        playButton = Button(image=imagemPlayRectMenu, pos=(500, 300), text_input="PLAY", font=get_font(65), base_color="#d7fcd4", hovering_color="White")
        quitButton = Button(image=imagemQuitRectMenu, pos=(500, 458), text_input="SAIR", font=get_font(65), base_color="#d7fcd4", hovering_color="White")

        janela.blit(menuText, menuRect)
        for button in [playButton, quitButton]:
            button.changeColor(menuMousePos)
            button.update(janela)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                terminar()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if playButton.checkForInput(menuMousePos):
                    play()
                if quitButton.checkForInput(menuMousePos):
                    terminar()
        
        
        hovering = playButton.rect.collidepoint(menuMousePos) or quitButton.rect.collidepoint(menuMousePos)
        set_system_cursor(pygame.SYSTEM_CURSOR_HAND if hovering else pygame.SYSTEM_CURSOR_ARROW)
        pygame.display.update()

def gameOverMenu():
    pygame.mouse.set_visible(True)
    
    while True:
        janela.blit(imagemFundoMenu, (0, 0))
        gameOverPos = pygame.mouse.get_pos()
        gameOverText = get_font(80).render("GAME OVER", True, "#b68f40")
        gameOverRect = gameOverText.get_rect(center=(500, 83))

        playAgainButton = Button(image=imagemPlayRectMenu, pos=(500, 300), text_input="JOGAR NOVAMENTE", font=get_font(20), base_color="#d7fcd4", hovering_color="White")
        quitButton = Button(image=imagemQuitRectMenu, pos=(500, 458), text_input="SAIR", font=get_font(65), base_color="#d7fcd4", hovering_color="White")

        janela.blit(gameOverText, gameOverRect)
        for button in [playAgainButton, quitButton]:
            button.changeColor(gameOverPos)
            button.update(janela)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                terminar()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if playAgainButton.checkForInput(gameOverPos):
                    play()
                if quitButton.checkForInput(gameOverPos):
                    terminar()

        
        hovering = playAgainButton.rect.collidepoint(gameOverPos) or quitButton.rect.collidepoint(gameOverPos)
        set_system_cursor(pygame.SYSTEM_CURSOR_HAND if hovering else pygame.SYSTEM_CURSOR_ARROW)
        
        pygame.display.update()


def gameOverBLink(janela, backgroundImg, get_font, titulo="GAME OVER", duracao_ms=1200, intervalo_ms=150):
    clock = pygame.time.Clock()
    inicio = pygame.time.get_ticks()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                terminar()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                terminar()
        
        decorrido = pygame.time.get_ticks() - inicio
        if decorrido >= duracao_ms:
            break

        visivel = ((decorrido // intervalo_ms) % 2) == 0

        janela.blit(backgroundImg, (0, 0))

        if visivel:
            text = get_font(80).render(titulo, True, "#b68f40")
            rect = text.get_rect(center=(500, 83))
            janela.blit(text, rect)

        pygame.display.update()
        clock.tick(60)

def fadeOut(janela, duracao_ms=500, color=(0,0,0), fps=60):
    clock = pygame.time.Clock()
    base = janela.copy()
    overlay = pygame.Surface(janela.get_size()).convert_alpha()
    overlay.fill(color)

    steps = max(1, int(duracao_ms/1000 * fps))
    for i in range(steps + 1):
        alpha = int(255 * (i / steps))
        janela.blit(base, (0, 0))
        overlay.set_alpha(alpha)
        janela.blit(overlay, (0, 0))
        pygame.display.update()
        clock.tick(fps)

def fadeIn(janela, target_surface, duracao_ms=500, color=(0, 0, 0), fps=60):
    clock = pygame.time.Clock()
    overlay = pygame.Surface(janela.get_size()).convert_alpha()
    overlay.fill(color)

    steps = max(1, int(duracao_ms/1000 * fps))
    for i in range(steps + 1):
        alpha = int(255 * (1 - (i/steps)))
        janela.blit(target_surface, (0, 0))
        overlay.set_alpha(alpha)
        janela.blit(overlay, (0, 0))
        pygame.display.update()
        clock.tick(fps)


def set_system_cursor(tipoCurosr):
    global CURRENT_CURSOR
    if CURRENT_CURSOR == tipoCurosr:
        return
    try:
        pygame.mouse.set_cursor(pygame.cursors.Cursor(tipoCurosr))
        CURRENT_CURSOR = tipoCurosr
    except Exception:
        pass







mainMenu()