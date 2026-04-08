import pygame
import random
import sys

# --- INICIALIZACIÓN ---
pygame.init()
ANCHO = 800
ALTO = 600
PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Asteroide Dodger: Deriva Espacial")
RELOJ = pygame.time.Clock()

# Colores
NEGRO = (10, 10, 20)
BLANCO = (255, 255, 255)
GRIS = (130, 130, 130)
GRIS_OSCURO = (70, 70, 70)
ROJO = (220, 50, 50)
VERDE_NEON = (57, 255, 20)
AZUL_METAL = (40, 50, 60)

# =====================================================================
# GENERADOR DE PIXEL ART
# =====================================================================
DISEÑO_ASTEROIDE = [
    "  XXXXX   ",
    " XXXXXXXX ",
    "XXOOXXXXXX",
    "XXXOOXXXXX",
    "XXXXXXXXOX",
    "XXXXXXOOOX",
    " XXXXXXXX ",
    "  XXXXXX  "
]

def crear_imagen(diseno, tamano_pixel):
    ancho_img = len(diseno[0]) * tamano_pixel
    alto_img = len(diseno) * tamano_pixel
    superficie = pygame.Surface((ancho_img, alto_img), pygame.SRCALPHA)
    for y, fila in enumerate(diseno):
        for x, char in enumerate(fila):
            if char == 'X': color = GRIS
            elif char == 'O': color = GRIS_OSCURO
            else: continue
            pygame.draw.rect(superficie, color, (x * tamano_pixel, y * tamano_pixel, tamano_pixel, tamano_pixel))
    return superficie

IMG_AST = crear_imagen(DISEÑO_ASTEROIDE, 5) 

class Asteroide:
    def __init__(self):
        # Posición inicial en el horizonte
        self.dir_x = random.uniform(-2.5, 2.5)
        self.dir_y = random.uniform(-1.5, 1.0) 
        self.z = random.uniform(20.0, 70.0)
        
        # EL SECRETO: Deriva (Movimiento lateral independiente)
        # Esto hace que crucen la pantalla en lugar de ir directo al centro
        self.deriva_x = random.uniform(-0.02, 0.02)
        self.deriva_y = random.uniform(-0.01, 0.01)

    def mover(self, velocidad_nave):
        # La nave avanza (Z disminuye)
        self.z -= velocidad_nave
        # El asteroide flota lateralmente (X e Y cambian)
        self.dir_x += self.deriva_x
        self.dir_y += self.deriva_y

def main():
    asteroides = [Asteroide() for _ in range(15)]
    estrellas = [(random.randint(0, ANCHO), random.randint(0, ALTO)) for _ in range(80)]
    
    nave_x = 0
    velocidad = 0.8
    puntuacion = 0
    jugando = True

    while jugando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT: jugando = False
                
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]: nave_x -= 15.0
        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]: nave_x += 15.0
        if teclas[pygame.K_q]: jugando = False

        nave_x = max(-800, min(800, nave_x))

        # --- LÓGICA DE ASTEROIDES ---
        for a in asteroides:
            a.mover(velocidad)
            if a.z <= 0:
                # Comprobar colisión ajustada
                offset_nave = nave_x / 1.0 
                pant_x = int((ANCHO / 2) + (a.dir_x * 400) - offset_nave)
                pant_y = int((ALTO / 2) + (a.dir_y * 400))
                
                if abs(pant_x - ANCHO/2) < 120 and pant_y > ALTO/2 - 50:
                    jugando = False 
                else:
                    # Resetear asteroide
                    a.__init__() # Reinicia sus valores llamando al constructor
                    puntuacion += 10
                    velocidad += 0.01 

        for i in range(len(estrellas)):
            ex, ey = estrellas[i]
            # Las estrellas también tienen una ligera deriva para acompañar el efecto
            ex = (ex - (nave_x * 0.05) - 1.0) % ANCHO
            ey = (ey + 0.5) % ALTO
            estrellas[i] = (ex, ey)

        # --- RENDERIZADO ---
        PANTALLA.fill(NEGRO)

        for ex, ey in estrellas:
            pygame.draw.rect(PANTALLA, BLANCO, (ex, ey, 2, 2))

        asteroides.sort(key=lambda ast: ast.z, reverse=True)
        
        for a in asteroides:
            if a.z > 0.1:
                factor = 400.0 / a.z
                offset_nave = nave_x / a.z 
                
                pant_x = int((ANCHO / 2) + (a.dir_x * factor) - offset_nave)
                pant_y = int((ALTO / 2) + (a.dir_y * factor))
                
                escala = max(10, int(800 / a.z)) 
                
                if -500 < pant_x < ANCHO+500 and -500 < pant_y < ALTO+500 and escala < 1500:
                    img_escalada = pygame.transform.scale(IMG_AST, (escala, int(escala * 0.8)))
                    rect_img = img_escalada.get_rect(center=(pant_x, pant_y))
                    PANTALLA.blit(img_escalada, rect_img.topleft)

        # --- CABINA DE LA NAVE ---
        alto_cabina = 120
        pygame.draw.rect(PANTALLA, AZUL_METAL, (0, ALTO - alto_cabina, ANCHO, alto_cabina))
        pygame.draw.rect(PANTALLA, VERDE_NEON, (0, ALTO - alto_cabina, ANCHO, 3))
        
        pygame.draw.polygon(PANTALLA, GRIS, [(80, ALTO), (130, ALTO-120), (180, ALTO)])
        pygame.draw.polygon(PANTALLA, GRIS, [(ANCHO-180, ALTO), (ANCHO-130, ALTO-120), (ANCHO-80, ALTO)])
        pygame.draw.circle(PANTALLA, ROJO, (130, ALTO-120), 8)
        pygame.draw.circle(PANTALLA, ROJO, (ANCHO-130, ALTO-120), 8)

        fuente = pygame.font.SysFont("Courier", 28, bold=True)
        PANTALLA.blit(fuente.render(f"PUNTOS: {puntuacion:05d}", True, VERDE_NEON), (ANCHO//2 - 100, ALTO - 80))
        PANTALLA.blit(fuente.render(f"MACH: {velocidad*10:.1f}", True, BLANCO), (30, ALTO - 80))

        pygame.display.flip()
        RELOJ.tick(60)

    PANTALLA.fill(ROJO)
    fuente_go = pygame.font.SysFont("Courier", 72, bold=True)
    PANTALLA.blit(fuente_go.render("IMPACTO", True, BLANCO), (ANCHO//2 - 150, ALTO//2 - 50))
    pygame.display.flip()
    pygame.time.wait(2000)
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()