import pygame

# Inicialización básica para fuentes y mixers
pygame.init()
pygame.font.init()
pygame.mixer.init()

# --- ARCHIVOS ---
ARCHIVO_MUSICA_TITULO = "musica_titulo.mp3" 
ARCHIVO_MUSICA_JUEGO = "musica_fondo.mp3" 
ARCHIVO_MUSICA_FINAL = "musica_final.mp3" 
ARCHIVO_RECORD = "high_score.json"

# --- CONFIGURACIÓN DE PANTALLA Y FPS ---
ANCHO_VENTANA = 800
ALTO_VENTANA = 600
FPS = 60
TITULO_VENTANA = "Muevete o Muerete"

# --- COLORES (RGB) ---
COLOR_FONDO_EXTERIOR = (20, 20, 25)      
COLOR_PISTA = (40, 44, 52)               
COLOR_LINEAS_CARRIL = (90, 95, 105)      
COLOR_JUGADOR = (0, 180, 255)            
COLOR_OBSTACULO = (230, 50, 50)          
COLOR_OBSTACULO_HILERA = (180, 40, 40)   
COLOR_PUNTOS_EXTRA = (50, 205, 50)       
COLOR_TEXTO = (255, 255, 255)            
COLOR_TEXTO_MUTED = (160, 160, 160)      
COLOR_CAJA_UI = (30, 30, 35)

# --- NUEVOS COLORES: PAREDES Y JUGADOR ---
COLOR_PARED_AZUL = (30, 144, 255)       # Azul Intenso para Pared
COLOR_PARED_NARANJA = (255, 140, 0)     # Naranja Intenso para Pared

COLOR_JUGADOR_AZUL = (135, 206, 250)    # Azul Claro / Celeste
COLOR_JUGADOR_NARANJA = (255, 190, 120) # Naranja Claro / Pastel

# --- DIMENSIONES Y CARRILES ---
ANCHO_PISTA = 360  
X_INICIO_PISTA = (ANCHO_VENTANA - ANCHO_PISTA) // 2  
ANCHO_CARRIL = ANCHO_PISTA // 3

# Posiciones dinamicas de los 3 carriles
CARRILES_X = [
    X_INICIO_PISTA + ANCHO_CARRIL // 2,                  
    X_INICIO_PISTA + ANCHO_CARRIL + ANCHO_CARRIL // 2,   
    X_INICIO_PISTA + ANCHO_CARRIL * 2 + ANCHO_CARRIL // 2 
]

# --- PARAMETROS DE ENTIDADES Y JUEGO ---
RADIO_JUGADOR = 15
JUGADOR_Y_OFFSET = 100  # Distancia desde la parte inferior

ANCHO_OBSTACULO = 50
ALTO_OBSTACULO = 50

ALTO_PARED_TRIPLE = 18  # Pared delgada que cruza los 3 carriles

RADIO_PUNTO_EXTRA = 18
VALOR_PUNTO_EXTRA = 100
INTERVALO_SPAWN_PUNTOS = 150

VELOCIDAD_INICIAL = 5.0
VELOCIDAD_MAXIMA = 12.0
VOLUMEN_MUSICA = 0.5
ZONA_CRITICA_MAX_Y = 200

# --- FUENTES ---
FUENTE_GRANDE = pygame.font.SysFont("Arial", 45, bold=True)
FUENTE_MEDIANA = pygame.font.SysFont("Arial", 28, bold=True)
FUENTE_PEQUENA = pygame.font.SysFont("Arial", 20)