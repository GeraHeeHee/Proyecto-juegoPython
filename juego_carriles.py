import pygame
import random
import json
import os

from config import *

# --- ARCHIVOS Y AUDIO ---

def cargar_record():
    if os.path.exists(ARCHIVO_RECORD):
        try:
            with open(ARCHIVO_RECORD, "r") as f:
                datos = json.load(f)
                return datos.get("high_score", 0)
        except Exception:
            return 0
    return 0

def guardar_record(nuevo_record):
    try:
        with open(ARCHIVO_RECORD, "w") as f:
            json.dump({"high_score": nuevo_record}, f)
    except Exception as e:
        print(f"No se pudo guardar el récord: {e}")

def reproducir_musica(archivo):
    if os.path.exists(archivo):
        try:
            pygame.mixer.music.load(archivo)
            pygame.mixer.music.set_volume(VOLUMEN_MUSICA)
            pygame.mixer.music.play(-1)
        except Exception as e:
            print(f"Error al reproducir {archivo}: {e}")

# --- CLASES ---

class Jugador:
    def __init__(self):
        self.carril_actual = 1  
        self.radio = RADIO_JUGADOR
        self.x = CARRILES_X[self.carril_actual]
        self.y = ALTO_VENTANA - JUGADOR_Y_OFFSET
        
        # Estado de color: "AZUL" o "NARANJA"
        self.color_estado = "AZUL"
        self.color = COLOR_JUGADOR_AZUL
        
        # Estela de movimiento (Motion Blur)
        self.estela = []  # Almacena listas: [x, y, opacidad]

    def cambiar_color(self):
        if self.color_estado == "AZUL":
            self.color_estado = "NARANJA"
            self.color = COLOR_JUGADOR_NARANJA
        else:
            self.color_estado = "AZUL"
            self.color = COLOR_JUGADOR_AZUL

    def mover(self, direccion):
        carril_anterior = self.carril_actual
        
        if direccion == "IZQUIERDA" and self.carril_actual > 0:
            self.carril_actual -= 1
        elif direccion == "DERECHA" and self.carril_actual < 2:
            self.carril_actual += 1
            
        if self.carril_actual != carril_anterior:
            # Generar puntos intermedios para la estela de movimiento
            pos_inicial = CARRILES_X[carril_anterior]
            pos_final = CARRILES_X[self.carril_actual]
            pasos = 4
            for i in range(pasos):
                x_intermedio = pos_inicial + (pos_final - pos_inicial) * (i / pasos)
                self.estela.append([x_intermedio, self.y, 180])
                
            self.x = pos_final

    def actualizar(self):
        # Desvanecer y limpiar puntos de la estela
        for punto in self.estela:
            punto[2] -= 25  # Reducir opacidad progresivamente
        self.estela = [p for p in self.estela if p[2] > 0]

    def dibujar(self, superficie):
        # Dibujar la estela de velocidad (Motion Blur)
        for x_estela, y_estela, alfa in self.estela:
            superficie_estela = pygame.Surface((self.radio * 2, self.radio * 2), pygame.SRCALPHA)
            color_con_alfa = (*self.color, max(0, int(alfa)))
            pygame.draw.circle(superficie_estela, color_con_alfa, (self.radio, self.radio), self.radio)
            superficie.blit(superficie_estela, (x_estela - self.radio, y_estela - self.radio))

        # Dibujar al jugador principal
        pygame.draw.circle(superficie, self.color, (self.x, self.y), self.radio)


class Obstaculo:
    def __init__(self, carril, velocidad, es_hilera=False):
        self.carril = carril
        self.ancho = ANCHO_OBSTACULO
        self.alto = ALTO_OBSTACULO
        self.x = CARRILES_X[self.carril] - self.ancho // 2
        self.y = -self.alto
        self.velocidad = velocidad
        self.color = COLOR_OBSTACULO_HILERA if es_hilera else COLOR_OBSTACULO

    def actualizar(self):
        self.y += self.velocidad

    def dibujar(self, superficie):
        pygame.draw.rect(superficie, self.color, (self.x, self.y, self.ancho, self.alto))

    def colisiona_con(self, jugador):
        limite_izq = self.x
        limite_der = self.x + self.ancho
        limite_sup = self.y
        limite_inf = self.y + self.alto

        cercano_x = max(limite_izq, min(jugador.x, limite_der))
        cercano_y = max(limite_sup, min(jugador.y, limite_inf))

        distancia_x = jugador.x - cercano_x
        distancia_y = jugador.y - cercano_y
        return ((distancia_x ** 2) + (distancia_y ** 2)) < (jugador.radio ** 2)


class ParedTriple:
    def __init__(self, velocidad):
        self.x = X_INICIO_PISTA
        self.ancho = ANCHO_PISTA
        self.alto = ALTO_PARED_TRIPLE
        self.y = -self.alto
        self.velocidad = velocidad
        
        # Selecciona aleatoriamente si es AZUL o NARANJA
        self.tipo_color = random.choice(["AZUL", "NARANJA"])
        self.color = COLOR_PARED_AZUL if self.tipo_color == "AZUL" else COLOR_PARED_NARANJA

    def actualizar(self):
        self.y += self.velocidad

    def dibujar(self, superficie):
        pygame.draw.rect(superficie, self.color, (self.x, self.y, self.ancho, self.alto))

    def colisiona_con(self, jugador):
        limite_sup = self.y
        limite_inf = self.y + self.alto
        
        cercano_y = max(limite_sup, min(jugador.y, limite_inf))
        distancia_y = jugador.y - cercano_y
        
        return abs(distancia_y) < jugador.radio


class PuntoExtra:
    def __init__(self, carril, velocidad):
        self.carril = carril
        self.radio = RADIO_PUNTO_EXTRA
        self.x = CARRILES_X[self.carril]
        self.y = -self.radio
        self.velocidad = velocidad

    def actualizar(self):
        self.y += self.velocidad

    def dibujar(self, superficie):
        pygame.draw.circle(superficie, COLOR_PUNTOS_EXTRA, (self.x, self.y), self.radio)
        pygame.draw.circle(superficie, COLOR_TEXTO, (self.x - 5, self.y - 5), 4) 

    def colisiona_con(self, jugador):
        distancia = ((self.x - jugador.x)**2 + (self.y - jugador.y)**2)**0.5
        return distancia < (self.radio + jugador.radio)


# --- FUNCIONES AUXILIARES DE LÓGICA Y DIBUJO ---

def obtener_carriles_bloqueados_en_zona_critica(obstaculos):
    carriles_ocupados = set()
    for obs in obstaculos:
        if isinstance(obs, Obstaculo) and obs.y < ZONA_CRITICA_MAX_Y:
            carriles_ocupados.add(obs.carril)
    return list(carriles_ocupados)

def dibujar_pista(pantalla):
    pantalla.fill(COLOR_FONDO_EXTERIOR)
    pygame.draw.rect(pantalla, COLOR_PISTA, (X_INICIO_PISTA, 0, ANCHO_PISTA, ALTO_VENTANA))
    for i in range(1, 3):
        linea_x = X_INICIO_PISTA + i * ANCHO_CARRIL
        pygame.draw.line(pantalla, COLOR_LINEAS_CARRIL, (linea_x, 0), (linea_x, ALTO_VENTANA), 2)


# =============================================================================
# --- FUNCIONES DE ESTADO DEL JUEGO ---
# =============================================================================

def estado_inicio(pantalla, reloj):
    reproducir_musica(ARCHIVO_MUSICA_TITULO)
    
    while True:
        reloj.tick(FPS)
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "SALIR"
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_SPACE:
                return "JUGANDO"

        # Dibujo del menú
        dibujar_pista(pantalla)
        
        s_overlay = pygame.Surface((ANCHO_PISTA, ALTO_VENTANA), pygame.SRCALPHA)
        s_overlay.fill((0, 0, 0, 180))
        pantalla.blit(s_overlay, (X_INICIO_PISTA, 0))

        txt_titulo = FUENTE_GRANDE.render("MUEVETE O MUERETE", True, COLOR_JUGADOR_AZUL)
        txt_instrucciones = FUENTE_MEDIANA.render("Esquiva los obstaculos y cambia al mismo color", True, COLOR_TEXTO)
        txt_instrucciones2 = FUENTE_PEQUENA.render("Presione ESPACIO para comenzar", True, COLOR_TEXTO)
        
        # --- SECCIÓN DE CONTROLES MOSTRADA EN PANTALLA ---
        txt_controles_lbl = FUENTE_MEDIANA.render("Controles:", True, COLOR_PUNTOS_EXTRA)
        txt_controles_izq = FUENTE_PEQUENA.render("Izquierda: A  /  <--  ", True, COLOR_TEXTO_MUTED)
        txt_controles_der = FUENTE_PEQUENA.render("Derecha:   D  /  -->  ", True, COLOR_TEXTO_MUTED)
        txt_controles_color = FUENTE_PEQUENA.render("Cambiar Color: Q / P", True, COLOR_TEXTO_MUTED)

        # --- SECCIÓN DE ADVERTENCIA ---
        txt_advertencia = FUENTE_MEDIANA.render("ADVERTENCIA", True, COLOR_TEXTO)
        txt_advertencia2 = FUENTE_PEQUENA.render("El siguiente juego puede resultar incomodo", True, COLOR_TEXTO)
        txt_advertencia3 = FUENTE_PEQUENA.render("para jugadores fotosensibles", True, COLOR_TEXTO)
        txt_advertencia4 = FUENTE_PEQUENA.render("juegue bajo precaución", True, COLOR_TEXTO)

        pantalla.blit(txt_titulo, (ANCHO_VENTANA // 2 - txt_titulo.get_width() // 2, 80))
        pantalla.blit(txt_instrucciones, (ANCHO_VENTANA // 2 - txt_instrucciones.get_width() // 2, 170))
        pantalla.blit(txt_instrucciones2, (ANCHO_VENTANA // 2 - txt_instrucciones2.get_width() // 2, 220))
        
        # Blit de Controles
        pantalla.blit(txt_controles_lbl, (ANCHO_VENTANA // 2 - txt_controles_lbl.get_width() // 2, 260))
        pantalla.blit(txt_controles_izq, (ANCHO_VENTANA // 2 - txt_controles_izq.get_width() // 2, 300))
        pantalla.blit(txt_controles_der, (ANCHO_VENTANA // 2 - txt_controles_der.get_width() // 2, 330))
        pantalla.blit(txt_controles_color, (ANCHO_VENTANA // 2 - txt_controles_color.get_width() // 2, 360))

        # Blit advertencia
        pantalla.blit(txt_advertencia, (ANCHO_VENTANA // 2 - txt_advertencia.get_width() // 2, 400))
        pantalla.blit(txt_advertencia2, (ANCHO_VENTANA // 2 - txt_advertencia2.get_width() // 2, 440))
        pantalla.blit(txt_advertencia3, (ANCHO_VENTANA // 2 - txt_advertencia3.get_width() // 2, 470))
        pantalla.blit(txt_advertencia4, (ANCHO_VENTANA // 2 - txt_advertencia4.get_width() // 2, 490))

        pygame.display.flip()


def estado_jugando(pantalla, reloj, record_historico):
    reproducir_musica(ARCHIVO_MUSICA_JUEGO)
    
    jugador = Jugador()
    obstaculos = []
    paredes_triples = []
    puntos_extra = []
    puntaje = 0
    velocidad_actual = VELOCIDAD_INICIAL
    
    spawn_timer_obstaculos = 0
    spawn_timer_puntos = 0
    conteo_hilera_pendiente = 0 
    conteo_inicial_hilera = 0 
    carril_hilera_actual = 0   
    cooldown_post_hilera = 0   

    while True:
        reloj.tick(FPS)
        
        # 1. EVENTOS
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "SALIR", puntaje
            if evento.type == pygame.KEYDOWN:
                # Izquierda: Flecha Izquierda, A
                if evento.key in (pygame.K_LEFT, pygame.K_a):
                    jugador.mover("IZQUIERDA")
                # Derecha: Flecha Derecha, D
                elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                    jugador.mover("DERECHA")
                # Cambiar Color: Q o P
                elif evento.key in (pygame.K_q, pygame.K_p):
                    jugador.cambiar_color()

        # 2. LÓGICA
        jugador.actualizar()

        if pygame.time.get_ticks() % 6 == 0:
            puntaje += 1

        velocidad_actual = min(VELOCIDAD_MAXIMA, 10.0 + (puntaje / 200.0))
        nivel_densidad = puntaje // 50
        intervalo_spawn = max(35, int(85 * (0.85 ** nivel_densidad)))

        if cooldown_post_hilera > 0:
            cooldown_post_hilera -= 1

        # Generación de Obstáculos
        if conteo_hilera_pendiente > 0:
            bloqueados = obtener_carriles_bloqueados_en_zona_critica(obstaculos)
            if len(bloqueados) >= 2 and carril_hilera_actual not in bloqueados and conteo_hilera_pendiente == conteo_inicial_hilera:
                conteo_hilera_pendiente = 0
                cooldown_post_hilera = 10
            else:
                obstaculos.append(Obstaculo(carril_hilera_actual, velocidad_actual, es_hilera=True))
                if conteo_hilera_pendiente == conteo_inicial_hilera and random.random() < 0.80: 
                    carriles_disponibles = [0, 1, 2]
                    carriles_disponibles.remove(carril_hilera_actual)
                    obstaculos.append(Obstaculo(random.choice(carriles_disponibles), velocidad_actual))

                conteo_hilera_pendiente -= 1
                if conteo_hilera_pendiente == 0:
                    cooldown_post_hilera = 0  
            spawn_timer_obstaculos = 0 

        elif cooldown_post_hilera > 0:
            spawn_timer_obstaculos = 0 

        elif nivel_densidad >= 1 and random.random() < 0.003:
            bloqueados = obtener_carriles_bloqueados_en_zona_critica(obstaculos)
            if len(bloqueados) == 0:
                conteo_hilera_pendiente = random.randint(10, 50)
                conteo_inicial_hilera = conteo_hilera_pendiente
                carril_hilera_actual = random.randint(0, 2)
            spawn_timer_obstaculos = 0 

        else:
            spawn_timer_obstaculos += 1
            if spawn_timer_obstaculos >= intervalo_spawn:
                bloqueados = obtener_carriles_bloqueados_en_zona_critica(obstaculos)
                carriles_disponibles = bloqueados if len(bloqueados) >= 2 else [0, 1, 2]
                
                if carriles_disponibles:
                    # Posibilidad de generar Pared TRIPLE
                    if random.random() < 0.25 and len(bloqueados) == 0:
                        paredes_triples.append(ParedTriple(velocidad_actual))
                    else:
                        probabilidad_doble = min(0.70, (nivel_densidad * 0.15))
                        permitir_doble = (random.random() < probabilidad_doble and nivel_densidad >= 1 and len(bloqueados) <= 1)
                        
                        if permitir_doble:
                            carril_salvavidas = random.choice(carriles_disponibles)
                            for carril in [0, 1, 2]:
                                if carril != carril_salvavidas:
                                    obstaculos.append(Obstaculo(carril, velocidad_actual))
                        else:
                            obstaculos.append(Obstaculo(random.choice(carriles_disponibles), velocidad_actual))

                spawn_timer_obstaculos = 0

        # Puntos Extra
        spawn_timer_puntos += 1
        if spawn_timer_puntos >= INTERVALO_SPAWN_PUNTOS:
            puntos_extra.append(PuntoExtra(random.randint(0, 2), velocidad_actual))
            spawn_timer_puntos = 0

        # Actualización de Obstáculos Estándar
        for obs in obstaculos[:]:
            obs.actualizar()
            if obs.y > ALTO_VENTANA:
                obstaculos.remove(obs)
            elif obs.colisiona_con(jugador):
                pygame.mixer.music.stop()
                return "GAME_OVER", puntaje

        # Actualización de Paredes TRIPLE
        for pared in paredes_triples[:]:
            pared.actualizar()
            if pared.y > ALTO_VENTANA:
                paredes_triples.remove(pared)
            elif pared.colisiona_con(jugador):
                if jugador.color_estado != pared.tipo_color:
                    pygame.mixer.music.stop()
                    return "GAME_OVER", puntaje

        # Actualización de Puntos Extra
        for p_extra in puntos_extra[:]:
            p_extra.actualizar()
            if p_extra.y > ALTO_VENTANA:
                puntos_extra.remove(p_extra)
            elif p_extra.colisiona_con(jugador):
                puntaje += VALOR_PUNTO_EXTRA
                puntos_extra.remove(p_extra)

        # 3. DIBUJO
        dibujar_pista(pantalla)

        for obs in obstaculos:
            obs.dibujar(pantalla)
        for pared in paredes_triples:
            pared.dibujar(pantalla)
        for p_extra in puntos_extra:
            p_extra.dibujar(pantalla)
        jugador.dibujar(pantalla)

        # UI Jugando
        caja_ancho, caja_alto = 180, 75
        caja_x = ANCHO_VENTANA - caja_ancho - 30
        caja_y = ALTO_VENTANA - caja_alto - 30

        pygame.draw.rect(pantalla, COLOR_CAJA_UI, (caja_x, caja_y, caja_ancho, caja_alto))
        pygame.draw.rect(pantalla, COLOR_TEXTO, (caja_x, caja_y, caja_ancho, caja_alto), 2)

        txt_puntaje_lbl = FUENTE_PEQUENA.render("Puntaje", True, COLOR_TEXTO_MUTED)
        txt_puntaje_val = FUENTE_MEDIANA.render(str(puntaje), True, COLOR_TEXTO)
        pantalla.blit(txt_puntaje_lbl, (caja_x + 10, caja_y + 8))
        pantalla.blit(txt_puntaje_val, (caja_x + 10, caja_y + 32))

        txt_record = FUENTE_PEQUENA.render(f"Récord: {record_historico}", True, COLOR_TEXTO_MUTED)
        pantalla.blit(txt_record, (ANCHO_VENTANA - txt_record.get_width() - 30, 30))
        
        txt_nivel = FUENTE_PEQUENA.render(f"Dificultad: x{nivel_densidad + 1}", True, COLOR_OBSTACULO)
        pantalla.blit(txt_nivel, (30, 30))

        pygame.display.flip()


def estado_game_over(pantalla, reloj, puntaje, record_historico):
    reproducir_musica(ARCHIVO_MUSICA_FINAL)
    if puntaje > record_historico:
        record_historico = puntaje
        guardar_record(record_historico)

    while True:
        reloj.tick(FPS)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "SALIR"
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_r:
                return "JUGANDO"

        # Dibujo Game Over
        pantalla.fill((0, 0, 0))
        txt_gameover = FUENTE_GRANDE.render("Fin del Juego", True, COLOR_OBSTACULO)
        txt_puntos_finales = FUENTE_MEDIANA.render(f"Puntaje alcanzado: {puntaje}", True, COLOR_TEXTO)
        
        if puntaje >= record_historico:
            txt_record_info = FUENTE_PEQUENA.render("¡NUEVO RÉCORD PERSONAL!", True, COLOR_PUNTOS_EXTRA)
        else:
            txt_record_info = FUENTE_PEQUENA.render(f"Récord actual: {record_historico}", True, COLOR_TEXTO_MUTED)

        txt_reiniciar = FUENTE_MEDIANA.render("Presione R para continuar", True, COLOR_TEXTO)

        pantalla.blit(txt_gameover, (ANCHO_VENTANA // 2 - txt_gameover.get_width() // 2, 160))
        pantalla.blit(txt_puntos_finales, (ANCHO_VENTANA // 2 - txt_puntos_finales.get_width() // 2, 250))
        pantalla.blit(txt_record_info, (ANCHO_VENTANA // 2 - txt_record_info.get_width() // 2, 310))
        pantalla.blit(txt_reiniciar, (ANCHO_VENTANA // 2 - txt_reiniciar.get_width() // 2, 400))

        pygame.display.flip()


# =============================================================================
# --- BUCLE PRINCIPAL / MÁQUINA DE ESTADOS ---
# =============================================================================

def main():
    pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
    pygame.display.set_caption(TITULO_VENTANA)
    reloj = pygame.time.Clock()

    record_historico = cargar_record()
    estado_actual = "INICIO"
    puntaje_ultimo = 0

    while estado_actual != "SALIR":
        if estado_actual == "INICIO":
            estado_actual = estado_inicio(pantalla, reloj)

        elif estado_actual == "JUGANDO":
            estado_actual, puntaje_ultimo = estado_jugando(pantalla, reloj, record_historico)
            
            if puntaje_ultimo > record_historico:
                record_historico = puntaje_ultimo

        elif estado_actual == "GAME_OVER":
            estado_actual = estado_game_over(pantalla, reloj, puntaje_ultimo, record_historico)

    pygame.quit()

if __name__ == "__main__":
    main()