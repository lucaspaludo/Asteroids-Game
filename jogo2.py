import pygame, random, math
from button import Button
import cv2

# --- Assets ---
imagemNave = pygame.image.load('assets/images/game/nave.png')
imagemAsteroide = pygame.image.load('assets/images/game/asteroide.png')
imagemRaio = pygame.image.load('assets/images/game/raio.png')
imagemFundo = pygame.image.load('assets/images/game/fundo.png')
imagemFundoMenu = pygame.image.load('assets/images/menu/Background.png')
imagemPlayRectMenu = pygame.image.load('assets/images/menu/PlayRect.png')
imagemQuitRectMenu = pygame.image.load('assets/images/menu/QuitRect.png')
videoFundo = cv2.VideoCapture("assets/videos/fundo.mp4")

# --- Config ---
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
VEL_RAIO_MODULO = 15

# Joystick tuning
JOY_DEADZONE = 0.35      # zona morta maior para evitar drift
ROT_SPEED_DEG = 6        # graus por frame

0
LARGURA_NAVE = imagemNave.get_width()
ALTURA_NAVE = imagemNave.get_height()
DISTANCIA_BOCA_NAVE = int(max(LARGURA_NAVE, ALTURA_NAVE) * 0.6)
LARGURA_RAIO = imagemRaio.get_width()
ALTURA_RAIO = imagemRaio.get_height()

current_cursor = None

# --- Init seguro (funciona sem joystick) ---
pygame.init()
pygame.joystick.init()
joystick = None
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()

janela = pygame.display.set_mode((LARGURA_JANELA, ALTURA_JANELA))
pygame.display.set_caption('Menu')


def get_font(size):
    return pygame.font.Font('assets/fonts/font.ttf', size)


def axis_with_deadzone(v, dz=JOY_DEADZONE):
    """Aplica deadzone em valor de eixo analógico (-1..1)."""
    return 0.0 if abs(v) < dz else v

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


def moverElemento(elemento):
    elemento['objRect'].x += elemento['vel'][0]
    elemento['objRect'].y += elemento['vel'][1]


def terminar():
    pygame.quit()
    exit()


def aguardarEntrada():
    # Aguarda entrada por teclado ou clique do mouse no “x” da janela.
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

recorde = 0
def play():
    relogio = pygame.time.Clock()
    pygame.mouse.set_visible(False)
    imagemFundoRedim = pygame.transform.scale(imagemFundo, (LARGURA_JANELA, ALTURA_JANELA))
    fonte = pygame.font.Font(None, 48)
    somFinal = pygame.mixer.Sound('assets/sounds/final.mp3')
    somRecorde = pygame.mixer.Sound('assets/sounds/recorde.mp3')
    somTiro = pygame.mixer.Sound('assets/sounds/tiro.mp3')
    pygame.mixer.music.load('assets/sounds/musica.mp3')
    global recorde

    while True:
        asteroides = []
        raios = []
        pontuacao = 0
        deve_continuar = True

        teclas = {}
        teclas['esquerda'] = teclas['direita'] = teclas['cima'] = teclas['baixo'] = teclas['giro_horario'] = teclas['giro_anti_horario'] = False
        contador = 0
        pygame.mixer.music.play(-1, 0, 0)

        posX = LARGURA_JANELA / 2
        posY = ALTURA_JANELA - 50
        jogador = {
            'objRect': pygame.Rect(posX, posY, LARGURA_NAVE, ALTURA_NAVE),
            'imagem': imagemNave,
            'vel': VEL_JOGADOR,
            'mask': pygame.mask.from_surface(imagemNave),
            'angulo': 0
        }

        while deve_continuar:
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

                    if evento.key == pygame.K_q:
                        teclas['giro_anti_horario'] = True
                    if evento.key == pygame.K_e:
                        teclas['giro_horario'] = True

                elif evento.type == pygame.JOYBUTTONDOWN:
                    # Botão A (0) atira
                    if evento.button == 0:
                        raios.append(criar_raio_alinhado(jogador))
                        somTiro.play()


                if evento.type == pygame.KEYUP:
                    if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                        teclas['esquerda'] = False
                    if evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                        teclas['direita'] = False
                    if evento.key == pygame.K_UP or evento.key == pygame.K_w:
                        teclas['cima'] = False
                    if evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                        teclas['baixo'] = False
                    if evento.key == pygame.K_SPACE:
                        raios.append(criar_raio_alinhado(jogador))
                        somTiro.play()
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

            # Fundo
            janela.blit(get_video_frame(), (0, 0))

            # HUD
            colocarTexto(f"Pontuação: {str(pontuacao)}", fonte, janela, 10, 0)
            colocarTexto(f"Recorde: {str(recorde)}", fonte, janela, 10, 40)

            # Spawn de asteroides
            contador += 1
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

            # Move/Desenha asteroides
            for asteroide in asteroides:
                moverElemento(asteroide)
                janela.blit(asteroide['imagem'], asteroide['objRect'])

            # Remove asteroide fora da tela
            for asteroide in asteroides[:]:
                topo_asteroide = asteroide['objRect'].top
                if topo_asteroide > ALTURA_JANELA:
                    asteroides.remove(asteroide)

            # Move/Desenha raios
            for raio in raios:
                moverElemento(raio)
                janela.blit(raio['imagem'], raio['objRect'])

            # Remove raio fora da tela
            for raio in raios[:]:
                base_raio = raio['objRect'].bottom
                if base_raio < 0:
                    raios.remove(raio)

            # --- CONTROLE ANALÓGICO (soma ao teclado) ---
            lx = ly = 0.0
            if joystick is not None and joystick.get_init():
                try:
                    lx = axis_with_deadzone(joystick.get_axis(0))  # esquerda/direita
                    ly = axis_with_deadzone(joystick.get_axis(1))  # cima/baixo
                except Exception:
                    lx, ly = 0.0, 0.0

                # intensidade do movimento (0 = parado, 1 = máximo)
                magnitude = min(1.0, math.sqrt(lx * lx + ly * ly))

                # aceleração suave — aumenta até +60% da velocidade normal
                vel_atual = jogador['vel'] * (1.0 + 0.6 * magnitude)

                # aplica movimento proporcional à intensidade
                jogador['objRect'].x += int(lx * vel_atual)
                jogador['objRect'].y += int(ly * vel_atual)

                # LT e RT controlam rotação
                try:
                    numaxes = joystick.get_numaxes()
                    lt_val = joystick.get_axis(4) if numaxes > 4 else 0.0  # LT
                    rt_val = joystick.get_axis(5) if numaxes > 5 else 0.0  # RT
                except Exception:
                    lt_val = rt_val = 0.0

                lt_val = axis_with_deadzone(lt_val)
                rt_val = axis_with_deadzone(rt_val)

                if rt_val > 0.0:
                    jogador['angulo'] -= ROT_SPEED_DEG
                if lt_val > 0.0:
                    jogador['angulo'] += ROT_SPEED_DEG

                jogador['objRect'].clamp_ip(pygame.Rect(0, 0, LARGURA_JANELA, ALTURA_JANELA))
            # --- FIM CONTROLE ANALÓGICO ---



            # Teclado ainda vale (soma ao analógico)
            moverJogador(jogador, teclas, (LARGURA_JANELA, ALTURA_JANELA))

            # Desenho/rotação da nave
            imagem_rotacionada = pygame.transform.rotate(imagemNave, jogador['angulo'])
            rect_rotacionado = imagem_rotacionada.get_rect(center=jogador['objRect'].center)
            jogador['mask'] = pygame.mask.from_surface(imagem_rotacionada)
            jogador['objRect'] = rect_rotacionado
            janela.blit(imagem_rotacionada, rect_rotacionado)

            # Colisões
            for asteroide in asteroides[:]:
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
        fadeOut(janela)
        fadeIn(janela, imagemFundoMenu)
        gameOverBlink(janela, imagemFundoMenu, get_font)
        gameOverMenu()
        somFinal.stop()


def fadeOut(janela, duracao_ms=500, color=(0, 0, 0), fps=60):
    clock = pygame.time.Clock()
    base = janela.copy()
    overlay = pygame.Surface(janela.get_size()).convert_alpha()
    overlay.fill(color)
    steps = max(1, int(duracao_ms / 1000 * fps))
    for i in range(1, steps + 1):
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
    steps = max(1, int(duracao_ms / 1000 * 60))
    for i in range(steps + 1):
        alpha = int(255 * (1 - (i / steps)))
        janela.blit(target_surface, (0, 0))
        overlay.set_alpha(alpha)
        janela.blit(overlay, (0, 0))
        pygame.display.update()
        clock.tick(fps)


def menuPrincipal():
    pygame.mouse.set_visible(True)
    selected_idx = 0
    analogico_neutro = True
    while True:
        janela.blit(imagemFundoMenu, (0, 0))
        menuMousePos = pygame.mouse.get_pos()
        menuText = get_font(80).render("ASTEROIDS", True, "#b68f40")
        menuRect = menuText.get_rect(center=(500, 83))

        playButton = Button(imagemPlayRectMenu, (500, 300), "PLAY", get_font(65), "#d7fcd4", "blue")
        quitButton = Button(imagemQuitRectMenu, (500, 458), "QUIT", get_font(65), "#d7fcd4", "red")

        buttons = [playButton, quitButton]

        for i, button in enumerate(buttons):
            button.set_selected(i == selected_idx)



        janela.blit(menuText, menuRect)



        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                terminar()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if playButton.checkForInput(menuMousePos):
                    play()
                if quitButton.checkForInput(menuMousePos):
                    terminar()
            if event.type == pygame.JOYHATMOTION:
                hat_x, hat_y = event.value
                if hat_y == -1: #para baixo
                    selected_idx = (selected_idx + 1) % len(buttons)
                elif hat_y == 1: #para cima
                    selected_idx = (selected_idx - 1) % len(buttons)
                
                for i, button in enumerate(buttons):
                    button.set_selected(i == selected_idx)
            if event.type == pygame.JOYAXISMOTION:
                if event.axis == 1: #eixo vetical do analógico esquerdo
                    valor = axis_with_deadzone(event.value)
                    if analogico_neutro:
                        if valor > 0: #empurrou para baixo 
                            selected_idx = (selected_idx + 1) % len(buttons)
                            analogico_neutro = False
                        elif valor < 0: #empurrou para cima
                            selected_idx = (selected_idx - 1) % len(buttons)
                            analogico_neutro = False
                        
                    #volta a aceitar novo movimento quando soltar
                    if valor == 0:
                        analogico_neutro = True
                    
                    for i, button in enumerate(buttons):
                        button.set_selected(i == selected_idx)

            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:
                    if selected_idx == 0:
                        play()
                    elif selected_idx == 1:
                        terminar()
                if event.button == 1:
                    terminar()

        for button in buttons:
            button.changeColor(menuMousePos)
            button.update(janela)

        hovering = playButton.rect.collidepoint(menuMousePos) or quitButton.rect.collidepoint(menuMousePos)
        if hovering:
            set_system_cursor(pygame.SYSTEM_CURSOR_HAND)
        else:
            set_system_cursor(pygame.SYSTEM_CURSOR_ARROW)
        pygame.display.update()

def fadeIn(janela, target_surface, duracao=500, color=(0, 0, 0), fps=60):
    clock = pygame.time.Clock()
    overlay = pygame.Surface(janela.get_size()).convert_alpha()
    overlay.fill(color)
    steps = max(1, int(duracao/1000 * fps))
    for i in range(steps + 1):
        alpha = int(255 * (1 - (i/steps)))
        janela.blit(target_surface, (0, 0))
        overlay.set_alpha(alpha)
        janela.blit(overlay, (0, 0))
        pygame.display.update()
        clock.tick(fps)

def gameOverBlink(janela, backgroundImg, get_font, titulo="GAME OVER", duracao_ms=1200, intervalo_ms=150):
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

        if visivel == True:
            text = get_font(80).render(titulo, True, "#b68f40")
            rect = text.get_rect(center=(500, 83))
            janela.blit(text, rect)
        
        pygame.display.update()
        clock.tick(60)



def gameOverMenu():
    pygame.mouse.set_visible(True)

    selected_idx = 0  
    analogico_neutro = True

    while True:
        janela.blit(imagemFundoMenu, (0, 0))
        gameOverPos = pygame.mouse.get_pos()

        gameOverText = get_font(80).render("GAME OVER", True, "#b68f40")
        gameOverRect = gameOverText.get_rect(center=(500, 83))

        playAgainButton = Button(imagemPlayRectMenu, (500, 300), "JOGAR NOVAMENTE", get_font(20), "#d7fcd4", "blue")
        quitButton = Button(imagemQuitRectMenu, (500, 458), "SAIR", get_font(65), "#d7fcd4", "red")

        buttons = [playAgainButton, quitButton]

        for i, b in enumerate(buttons):
            b.set_selected(i == selected_idx)

        janela.blit(gameOverText, gameOverRect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                terminar()

           
            if event.type == pygame.MOUSEBUTTONDOWN:
                if playAgainButton.checkForInput(gameOverPos):
                    play()
                if quitButton.checkForInput(gameOverPos):
                    terminar()

            if event.type == pygame.JOYHATMOTION:
                hat_x, hat_y = event.value
                if hat_y == -1:      # para baixo
                    selected_idx = (selected_idx + 1) % len(buttons)
                elif hat_y == 1:     # para cima
                    selected_idx = (selected_idx - 1) % len(buttons)

                for i, b in enumerate(buttons):
                    b.set_selected(i == selected_idx)
            
            if event.type == pygame.JOYAXISMOTION:
                if event.axis == 1: #eixo vetical do analógico esquerdo
                    valor = axis_with_deadzone(event.value)
                    if analogico_neutro:
                        if valor > 0: #empurrou para baixo 
                            selected_idx = (selected_idx + 1) % len(buttons)
                            analogico_neutro = False
                        elif valor < 0: #empurrou para cima
                            selected_idx = (selected_idx - 1) % len(buttons)
                            analogico_neutro = False
                        
                    #volta a aceitar novo movimento quando soltar
                    if valor == 0:
                        analogico_neutro = True
                    
                    for i, button in enumerate(buttons):
                        button.set_selected(i == selected_idx)

            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:  
                    if selected_idx == 0:
                        play()
                    elif selected_idx == 1:
                        terminar()
                if event.button == 1:  #
                    terminar()
            

        for button in buttons:
            button.changeColor(gameOverPos)
            button.update(janela)

        hovering = playAgainButton.rect.collidepoint(gameOverPos) or quitButton.rect.collidepoint(gameOverPos)
        if hovering:
            set_system_cursor(pygame.SYSTEM_CURSOR_HAND)
        else:
            set_system_cursor(pygame.SYSTEM_CURSOR_ARROW)

        pygame.display.update()


def set_system_cursor(tipoCursor):
    global current_cursor
    if current_cursor == tipoCursor:
        return
    try:
        pygame.mouse.set_cursor(pygame.cursors.Cursor(tipoCursor))
        current_cursor = tipoCursor
    except Exception:
        pass

def get_video_frame():
    global videoFundo
    ok, frame = videoFundo.read()

    if not ok:
        # Se terminou o vídeo, reinicia
        videoFundo.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ok, frame = videoFundo.read()
    
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame = cv2.resize(frame, (LARGURA_JANELA, ALTURA_JANELA))

    # Converte o frame do OpenCV para Surface do Pygame
    frame_surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))

    return frame_surface

menuPrincipal()
