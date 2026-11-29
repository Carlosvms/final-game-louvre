import pygame
import sys
import random
import math

pygame.init()
pygame.mixer.init() 

LARGURA = 800
ALTURA = 600
TAMANHO_BLOCO = 40 
VELOCIDADE_PADRAO = 4

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Roubo ao Louvre")

# PALETA DE CORES
FUNDO_JOGO = (150, 150, 160) 
AZUL_MUSEU = (15, 15, 30)       
DOURADO = (255, 215, 0)         
BRANCO = (255, 255, 255)    
PRETO = (0, 0, 0)
AZUL_PRISAO = (40, 50, 80)      
VERMELHO_FORTE = (255, 50, 50)  
VERDE_DINHEIRO = (30, 130, 30)  

try:
    # Carregamento de Imagens
    def carregar(nome, tamanho, alpha=True):
        img = pygame.image.load(nome)
        if alpha: img = img.convert_alpha()
        else: img = img.convert()
        return pygame.transform.scale(img, (tamanho, tamanho))

    # Carrega a parede, com recorte manual
    sheet_parede = pygame.image.load("parede.jpg").convert()
    corte_parede = sheet_parede.subsurface((0, 0, 100, 100))
    img_parede = pygame.transform.scale(corte_parede, (TAMANHO_BLOCO, TAMANHO_BLOCO))

    img_ladrao = carregar("ladrao.png", TAMANHO_BLOCO)
    img_guarda = carregar("guarda.png", TAMANHO_BLOCO)

    imgs_tesouros = [
        carregar("broche.jpg", TAMANHO_BLOCO - 15), 
        carregar("tiara.png", TAMANHO_BLOCO - 15),
        carregar("colar.png", TAMANHO_BLOCO - 15)
    ]
    
    # Carregamento de Áudio
    som_coleta = pygame.mixer.Sound('treasure collect.wav')
    som_game_over = pygame.mixer.Sound('siren police.wav')
    pygame.mixer.music.load('stealth loop.mp3')
except Exception as e:
    print(f"ERRO: Assets não encontrados. Verifique a pasta: {e}")
    sys.exit()

# --- MAPA (Mantido) ---
layout_mapa = [
    "11111111111111111111",
    "12021000001000000021", 
    "10111110111110111101",
    "12000000002000000021", 
    "10111011110111101101",
    "10200210000000120201", 
    "11111010111110101111",
    "12000200020000000021", 
    "11111010111110101111",
    "10202010000000100201", 
    "10111011111111101101",
    "10000200000000000001", 
    "10101011101011101011",
    "12000000000000000221", 
    "11111111111111111111"
]

def criar_mundo():
    paredes = []
    tesouros = []
    guardas = []
    
    spawn_guardas = [(360, 280), (40, 520), (720, 40)]

    for linha_idx, linha in enumerate(layout_mapa):
        for col_idx, caractere in enumerate(linha):
            x = col_idx * TAMANHO_BLOCO
            y = linha_idx * TAMANHO_BLOCO
            
            if caractere == "1":
                paredes.append(pygame.Rect(x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
            elif caractere == "2":
                img_item = random.choice(imgs_tesouros)
                tesouros.append({"rect": pygame.Rect(x + 12, y + 12, 16, 16), "img": img_item})
    
    for pos in spawn_guardas:
        guardas.append({
            "rect": pygame.Rect(pos[0], pos[1], 30, 30), 
            "vel_x": random.choice([-2, 2]),
            "vel_y": 0,
            "timer_random": 0
        })
    
    jogador_rect = pygame.Rect(45, 45, 30, 30)
    return paredes, tesouros, guardas, jogador_rect

def desenhar_texto(txt, tamanho, cor, x, y, centralizado=True):
    fonte = pygame.font.SysFont("Verdana", tamanho, True)
    texto_surf = fonte.render(txt, True, cor)
    if centralizado:
        rect = texto_surf.get_rect(center=(x, y))
        tela.blit(texto_surf, rect)
    else:
        tela.blit(texto_surf, (x, y))

estado = "MENU"
paredes, tesouros, guardas, jogador = [], [], [], None
pontuacao = 0
vel_x_jogador = 0
vel_y_jogador = 0

relogio = pygame.time.Clock()

while True:
    relogio.tick(60)
    tempo_atual = pygame.time.get_ticks()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        
        if evento.type == pygame.KEYDOWN:
            if estado == "MENU":
                if evento.key == pygame.K_RETURN:
                    paredes, tesouros, guardas, jogador = criar_mundo()
                    pontuacao = 0
                    vel_x_jogador, vel_y_jogador = 0, 0
                    estado = "JOGANDO"
            
            elif estado == "JOGANDO":
                if evento.key == pygame.K_LEFT:
                    vel_x_jogador, vel_y_jogador = -VELOCIDADE_PADRAO, 0
                elif evento.key == pygame.K_RIGHT:
                    vel_x_jogador, vel_y_jogador = VELOCIDADE_PADRAO, 0
                elif evento.key == pygame.K_UP:
                    vel_x_jogador, vel_y_jogador = 0, -VELOCIDADE_PADRAO
                elif evento.key == pygame.K_DOWN:
                    vel_x_jogador, vel_y_jogador = 0, VELOCIDADE_PADRAO

            elif estado in ["GAMEOVER", "VITORIA"]:
                if evento.key == pygame.K_r:
                    estado = "MENU"

    if estado == "MENU":
        pygame.mixer.music.stop() 
        tela.fill(AZUL_MUSEU)
        
        # Desenho do Menu
        desenhar_texto("ROUBO AO LOUVRE", 55, PRETO, LARGURA//2 + 3, ALTURA//3 - 17)
        desenhar_texto("ROUBO AO LOUVRE", 55, DOURADO, LARGURA//2, ALTURA//3 - 20)
        pygame.draw.rect(tela, DOURADO, (LARGURA//2 - 250, ALTURA//3 - 70, 500, 100), 2)
        desenhar_texto("Obras de Arte: 20 / Guardas: 3", 22, BRANCO, LARGURA//2, ALTURA//2 - 40)
        desenhar_texto("Use as setas para fugir", 20, BRANCO, LARGURA//2, ALTURA//2)

        cor_flash = VERMELHO_FORTE if (tempo_atual // 500) % 2 == 0 else BRANCO 
        desenhar_texto("Pressione [ ENTER ] para começar", 30, cor_flash, LARGURA//2, ALTURA//2 + 80)
        
        tela.blit(img_ladrao, (LARGURA//2 - 60, ALTURA - 150))
        tela.blit(img_guarda, (LARGURA//2 + 20, ALTURA - 150))

    elif estado == "JOGANDO":
        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1) 

        tela.fill(FUNDO_JOGO)
                
        jogador.x += vel_x_jogador
        for parede in paredes:
            if jogador.colliderect(parede):
                jogador.x -= vel_x_jogador 
                vel_x_jogador = 0        
        jogador.y += vel_y_jogador
        for parede in paredes:
            if jogador.colliderect(parede):
                jogador.y -= vel_y_jogador 
                vel_y_jogador = 0         
        
        jogador.clamp_ip(tela.get_rect())

        for guarda in guardas:
            guarda["timer_random"] = (guarda["timer_random"] + 1) % 60 
            
            if guarda["timer_random"] == 0:
                dir_x = random.choice([-2, 2, 0])
                dir_y = random.choice([-2, 2, 0])
                # Garante que não ande na diagonal
                if dir_x != 0: guarda["vel_x"], guarda["vel_y"] = dir_x, 0
                else: guarda["vel_x"], guarda["vel_y"] = 0, dir_y

            guarda["rect"].x += guarda["vel_x"]
            guarda["rect"].y += guarda["vel_y"]
            
            # Colisão Guarda vs Parede
            for parede in paredes:
                if guarda["rect"].colliderect(parede):
                    guarda["rect"].x -= guarda["vel_x"] 
                    guarda["rect"].y -= guarda["vel_y"] 
                    guarda["timer_random"] = 59 
            
            # Colisão Guarda vs Jogador
            if guarda["rect"].colliderect(jogador):
                pygame.mixer.music.stop()
                if som_game_over: som_game_over.play()
                estado = "GAMEOVER"


        # Colisão com Itens
        for item in tesouros[:]:
            if jogador.colliderect(item["rect"]):
                tesouros.remove(item)
                pontuacao += 200 
                if som_coleta: som_coleta.play() 
        
        if not tesouros:
            pygame.mixer.music.stop()
            estado = "VITORIA"

        for parede in paredes: tela.blit(img_parede, parede)
        for item in tesouros: tela.blit(item["img"], (item["rect"].x-2, item["rect"].y-2)) 
        for guarda in guardas: tela.blit(img_guarda, (guarda["rect"].x-5, guarda["rect"].y-5)) 
        tela.blit(img_ladrao, (jogador.x-5, jogador.y-5)) 
        
        pygame.draw.rect(tela, AZUL_MUSEU, (0, 0, LARGURA, 40))
        desenhar_texto(f"R$ {pontuacao}", 25, DOURADO, 20, 20, centralizado=False)
        desenhar_texto(f"Obras Restantes: {len(tesouros)}", 20, BRANCO, LARGURA - 150, 20, centralizado=False)

    elif estado == "GAMEOVER":
        tela.fill(AZUL_PRISAO) 
        desenhar_texto("PRESO!", 80, VERMELHO_FORTE, LARGURA//2, ALTURA//2 - 50) 
        desenhar_texto(f"Prejuízo: R$ {pontuacao}", 30, BRANCO, LARGURA//2, ALTURA//2 + 30)
        desenhar_texto("[ R ] para tentar de novo", 20, BRANCO, LARGURA//2, ALTURA - 100)

    elif estado == "VITORIA":
        tela.fill(VERDE_DINHEIRO) 
        desenhar_texto("ROUBO PERFEITO!", 60, DOURADO, LARGURA//2, ALTURA//2 - 50) 
        desenhar_texto(f"Lucro Total: R$ {pontuacao}", 30, AZUL_MUSEU, LARGURA//2, ALTURA//2 + 30)
        desenhar_texto("[ R ] Jogar Novamente", 20, BRANCO, LARGURA//2, ALTURA - 100)

    pygame.display.flip()