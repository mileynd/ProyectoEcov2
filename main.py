import random
import sys
from pathlib import Path

import pygame

from config.settings import *
from entities.enemigo import Enemigo
from entities.jugador import Jugador
from entities.orbe_luz import OrbeLuz
from systems.camera import Camera
from world.niveles import NIVELES


# ==========================================================
# RUTAS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
CARPETA_SONIDOS = BASE_DIR / "sounds"


# ==========================================================
# INICIALIZACIÓN
# ==========================================================

pygame.init()

audio_disponible = True

try:
    pygame.mixer.init(
        frequency=44100,
        size=-16,
        channels=2,
        buffer=512
    )

    pygame.mixer.set_num_channels(12)

except pygame.error as error:
    audio_disponible = False

    print(
        f"[AVISO] Audio no disponible: {error}"
    )


ventana = pygame.display.set_mode(
    (ANCHO, ALTO)
)

pygame.display.set_caption(TITULO)

reloj = pygame.time.Clock()


# ==========================================================
# FUENTES
# ==========================================================

fuente_grande = pygame.font.SysFont(
    "consolas",
    48,
    bold=True
)

fuente_mediana = pygame.font.SysFont(
    "consolas",
    23,
    bold=True
)

fuente_pequena = pygame.font.SysFont(
    "consolas",
    17
)


# ==========================================================
# SONIDOS
# ==========================================================

def cargar_sonido(
    nombre,
    volumen
):
    if not audio_disponible:
        return None

    ruta = CARPETA_SONIDOS / nombre

    if not ruta.exists():
        print(
            f"[AVISO] Falta el sonido: {ruta}"
        )

        return None

    try:
        sonido = pygame.mixer.Sound(
            str(ruta)
        )

        sonido.set_volume(volumen)

        return sonido

    except pygame.error as error:
        print(
            f"[AVISO] No se pudo cargar "
            f"{nombre}: {error}"
        )

        return None


sonidos_pasos = [
    cargar_sonido(
        f"paso{i}.wav",
        VOLUMEN_PASOS
    )
    for i in range(1, 6)
]

sonidos_pasos = [
    sonido
    for sonido in sonidos_pasos
    if sonido is not None
]

sonido_pulso = cargar_sonido(
    "clap.wav",
    VOLUMEN_PULSO
)

sonido_orbe = cargar_sonido(
    "orbe.wav",
    VOLUMEN_ORBE
)


# ==========================================================
# MÚSICA DINÁMICA
# ==========================================================

archivos_musica = {
    "ambient": CARPETA_SONIDOS / "ambient.ogg",
    "tension": CARPETA_SONIDOS / "tension.ogg",
    "chase": CARPETA_SONIDOS / "chase.ogg"
}

musica_actual = None


def cambiar_musica(tipo):
    global musica_actual

    if not audio_disponible:
        return

    ruta = archivos_musica.get(tipo)

    # Si no existe tensión o persecución,
    # continúa usando la música ambiental.
    if ruta is None or not ruta.exists():
        tipo = "ambient"
        ruta = archivos_musica["ambient"]

    if not ruta.exists():
        return

    if musica_actual == tipo:
        return

    try:
        pygame.mixer.music.stop()

        pygame.mixer.music.load(
            str(ruta)
        )

        pygame.mixer.music.set_volume(
            VOLUMEN_MUSICA
        )

        pygame.mixer.music.play(
            -1,
            fade_ms=500
        )

        musica_actual = tipo

    except pygame.error as error:
        print(
            f"[AVISO] Error de música: {error}"
        )


def actualizar_musica(
    jugador,
    enemigos
):
    enemigos_activos = [
        enemigo
        for enemigo in enemigos
        if enemigo.activo
    ]

    if not enemigos_activos:
        cambiar_musica("ambient")
        return

    distancia_minima = min(
        enemigo.pos.distance_to(
            jugador.rect.center
        )
        for enemigo in enemigos_activos
    )

    if distancia_minima < 180:
        cambiar_musica("chase")

    else:
        cambiar_musica("tension")


cambiar_musica("ambient")


# ==========================================================
# CREAR NIVEL
# ==========================================================
def crear_enemigos(nivel):
    return [
        Enemigo(
            x,
            y,
            nivel.VELOCIDAD_ENEMIGOS
        )
        for x, y
        in nivel.ENEMIGOS_INICIO
    ]


def crear_nivel(indice):
    nivel = NIVELES[indice]

    jugador = Jugador(
        nivel.JUGADOR_INICIO
    )

    enemigos = crear_enemigos(nivel)

    orbes = [
        OrbeLuz(x, y)
        for x, y
        in nivel.ORBES_LUZ
    ]

    camera = Camera(
        nivel.ANCHO_MAPA,
        nivel.ALTO_MAPA
    )

    camera.actualizar(
        jugador.rect
    )

    return (
        nivel,
        jugador,
        enemigos,
        orbes,
        camera
    )


# ==========================================================
# TEXTO
# ==========================================================

def texto_centrado(
    texto,
    fuente,
    color,
    y
):
    superficie = fuente.render(
        texto,
        True,
        color
    )

    rectangulo = superficie.get_rect(
        center=(
            ANCHO // 2,
            y
        )
    )

    ventana.blit(
        superficie,
        rectangulo
    )


def pantalla_estado(
    titulo,
    subtitulo,
    color
):
    capa = pygame.Surface(
        (ANCHO, ALTO),
        pygame.SRCALPHA
    )

    capa.fill(
        (0, 0, 0, 215)
    )

    ventana.blit(
        capa,
        (0, 0)
    )

    texto_centrado(
        titulo,
        fuente_grande,
        color,
        ALTO // 2 - 45
    )

    texto_centrado(
        subtitulo,
        fuente_mediana,
        GRIS_CLARO,
        ALTO // 2 + 25
    )


# ==========================================================
# TRANSICIÓN ENTRE MAPAS
# ==========================================================

def mostrar_transicion(
    numero_nivel,
    nombre_nivel
):
    for frame in range(90):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False

        ventana.fill(NEGRO)

        if frame < 20:
            alpha = int(
                frame / 20 * 255
            )

        elif frame > 70:
            alpha = int(
                (90 - frame)
                / 20
                * 255
            )

        else:
            alpha = 255

        texto1 = fuente_grande.render(
            f"NIVEL {numero_nivel}",
            True,
            BLANCO
        )

        texto2 = fuente_mediana.render(
            nombre_nivel,
            True,
            AZUL_CLARO
        )

        texto1.set_alpha(alpha)
        texto2.set_alpha(alpha)

        ventana.blit(
            texto1,
            texto1.get_rect(
                center=(
                    ANCHO // 2,
                    ALTO // 2 - 35
                )
            )
        )

        ventana.blit(
            texto2,
            texto2.get_rect(
                center=(
                    ANCHO // 2,
                    ALTO // 2 + 30
                )
            )
        )

        pygame.display.flip()
        reloj.tick(FPS)

    return True


# ==========================================================
# LUZ TEMPORAL
# ==========================================================

def dibujar_luz_temporal(
    nivel,
    jugador,
    enemigos,
    camera
):
    if not jugador.tiene_luz():
        return

    centro_mundo = pygame.Vector2(
        jugador.rect.center
    )

    centro_pantalla = camera.aplicar_punto(
        jugador.rect.center
    )

    capa = pygame.Surface(
        (ANCHO, ALTO),
        pygame.SRCALPHA
    )

    pygame.draw.circle(
        capa,
        (60, 170, 220, 38),
        centro_pantalla,
        RADIO_LUZ
    )

    ventana.blit(
        capa,
        (0, 0)
    )

    # Mostrar paredes cercanas.
    for pared in nivel.PAREDES:
        distancia = centro_mundo.distance_to(
            pygame.Vector2(
                pared.center
            )
        )

        margen = max(
            pared.width,
            pared.height
        ) / 2

        if distancia <= RADIO_LUZ + margen:
            pygame.draw.rect(
                ventana,
                (70, 130, 160),
                camera.aplicar_rect(
                    pared
                ),
                2
            )

    # Mostrar la salida si está cerca.
    distancia_salida = centro_mundo.distance_to(
        pygame.Vector2(
            nivel.SALIDA.center
        )
    )

    if distancia_salida <= RADIO_LUZ:
        pygame.draw.rect(
            ventana,
            AZUL_CLARO,
            camera.aplicar_rect(
                nivel.SALIDA
            ),
            3
        )


# ==========================================================
# HUD
# ==========================================================

def dibujar_hud(
    nivel_actual,
    nivel,
    jugador,
    orbes_recogidos
):
    nivel_texto = fuente_pequena.render(
        (
            f"Nivel {nivel_actual + 1}: "
            f"{nivel.NOMBRE}"
        ),
        True,
        GRIS_CLARO
    )
    
    vidas_texto = fuente_pequena.render(
    f"VIDAS: {jugador.vidas}",
    True,
    ROJO
    )

    ventana.blit(
    vidas_texto,
    (14, 62)
    )



    ventana.blit(
        nivel_texto,
        (14, 12)
    )

    objetos_texto = fuente_pequena.render(
        f"Orbes: {orbes_recogidos}",
        True,
        AZUL_CLARO
    )

    ventana.blit(
        objetos_texto,
        (14, 37)
    )

    if jugador.tiene_luz():
        segundos = (
            jugador.tiempo_luz_restante()
        )

        texto_luz = fuente_pequena.render(
            f"LUZ: {segundos:.1f} s",
            True,
            AZUL_CLARO
        )

    elif jugador.pulso_disponible():
        texto_luz = fuente_pequena.render(
            "PULSO LISTO",
            True,
            VERDE
        )

    else:
        texto_luz = fuente_pequena.render(
            "PULSO RECARGANDO",
            True,
            AMARILLO
        )

    ventana.blit(
        texto_luz,
        (
            ANCHO
            - texto_luz.get_width()
            - 14,
            12
        )
    )


# ==========================================================
# DIBUJAR EL MUNDO
# ==========================================================

def dibujar_mundo(
    nivel_actual,
    nivel,
    jugador,
    enemigos,
    orbes,
    camera,
    orbes_recogidos
):
    ventana.fill(NEGRO)

    dibujar_luz_temporal(
        nivel,
        jugador,
        enemigos,
        camera
    )

    jugador.dibujar_ecos(
        ventana,
        camera
    )

    for orbe in orbes:
        orbe.dibujar(
            ventana,
            camera
        )

    for enemigo in enemigos:
        distancia = enemigo.pos.distance_to(
            jugador.rect.center
        )

        visible_por_luz = (
            jugador.tiene_luz()
            and distancia <= RADIO_LUZ
        )

        enemigo.dibujar(
            ventana,
            camera,
            visible_por_luz
        )

    posicion_jugador = (
        camera.aplicar_punto(
            jugador.rect.center
        )
    )

    if jugador.debe_dibujarse():

       pygame.draw.circle(
        ventana,
        ROJO,
        posicion_jugador,
        RADIO_JUGADOR
    )
       pygame.draw.circle(
        ventana,
        BLANCO,
        posicion_jugador,
        RADIO_JUGADOR,
        1
    )

    dibujar_hud(
        nivel_actual,
        nivel,
        jugador,
        orbes_recogidos
    )


# ==========================================================
# VARIABLES DEL JUEGO
# ==========================================================

nivel_actual = 0
orbes_recogidos = 0

(
    nivel,
    jugador,
    enemigos,
    orbes,
    camera
) = crear_nivel(nivel_actual)

tiempo_ultimo_paso = 0

estado = "menu"
running = True


# ==========================================================
# BUCLE PRINCIPAL
# ==========================================================

while running:

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            running = False

        elif evento.type == pygame.KEYDOWN:

            if evento.key == pygame.K_ESCAPE:
                running = False

            elif (
                estado == "menu"
                and evento.key == pygame.K_RETURN
            ):
                estado = "jugando"

                if not mostrar_transicion(
                    nivel_actual + 1,
                    nivel.NOMBRE
                ):
                    running = False

            elif evento.key == pygame.K_p:

                if estado == "jugando":
                    estado = "pausa"

                    if audio_disponible:
                        pygame.mixer.music.pause()

                elif estado == "pausa":
                    estado = "jugando"

                    if audio_disponible:
                        pygame.mixer.music.unpause()

            elif (
                estado == "jugando"
                and evento.key == pygame.K_SPACE
            ):
                if jugador.emitir():
                    if sonido_pulso is not None:
                        sonido_pulso.stop()
                        sonido_pulso.play()

            elif (
                estado == "game_over"
                and evento.key == pygame.K_r
            ):
                (
                    nivel,
                    jugador,
                    enemigos,
                    orbes,
                    camera
                ) = crear_nivel(
                    nivel_actual
                )

                tiempo_ultimo_paso = 0
                estado = "jugando"

                cambiar_musica(
                    "ambient"
                )

            elif (
                estado == "victoria_final"
                and evento.key == pygame.K_r
            ):
                nivel_actual = 0
                orbes_recogidos = 0

                (
                    nivel,
                    jugador,
                    enemigos,
                    orbes,
                    camera
                ) = crear_nivel(
                    nivel_actual
                )

                estado = "jugando"

                mostrar_transicion(
                    nivel_actual + 1,
                    nivel.NOMBRE
                )

    # ======================================================
    # MENÚ
    # ======================================================

    if estado == "menu":
        ventana.fill(NEGRO)

        texto_centrado(
            "PROYECTO ECO",
            fuente_grande,
            AZUL_CLARO,
            ALTO // 2 - 100
        )

        texto_centrado(
            "Escucha. Revela. Sobrevive.",
            fuente_mediana,
            BLANCO,
            ALTO // 2 - 30
        )

        texto_centrado(
            "Tres niveles te esperan",
            fuente_mediana,
            GRIS_CLARO,
            ALTO // 2 + 20
        )

        texto_centrado(
            "Presiona ENTER para comenzar",
            fuente_mediana,
            VERDE,
            ALTO // 2 + 85
        )

    # ======================================================
    # JUGANDO
    # ======================================================

    elif estado == "jugando":

        jugador_se_movio = jugador.mover(
            nivel.PAREDES
        )

        ahora = pygame.time.get_ticks()

        if (
            jugador_se_movio
            and ahora - tiempo_ultimo_paso
            >= INTERVALO_PASOS
        ):
            if sonidos_pasos:
                random.choice(
                    sonidos_pasos
                ).play()

            jugador.emitir_paso()

            tiempo_ultimo_paso = ahora

        camera.actualizar(
            jugador.rect
        )

        jugador.actualizar_ecos(
            nivel.PAREDES,
            nivel.SALIDA
        )

        # Recoger orbes.
        for orbe in orbes:
            if orbe.intentar_recoger(
                jugador.rect
            ):
                jugador.activar_luz()

                orbes_recogidos += 1

                if sonido_orbe is not None:
                    sonido_orbe.play()

        # Actualizar enemigos.
        for enemigo in enemigos:
            enemigo.activar_si_eco_cerca(
                jugador.ecos
            )

            enemigo.actualizar(
                jugador.rect.center,
                nivel.PAREDES,
                enemigos
            )

        actualizar_musica(
            jugador,
            enemigos
        )

        jugador_atrapado = any(
            enemigo.colision_jugador(
                jugador.rect.center
            )
            for enemigo in enemigos
        )

        if jugador_atrapado:

           dano_aplicado = jugador.recibir_dano()

           if dano_aplicado:

            if jugador.vidas <= 0:

                estado = "game_over"

                cambiar_musica(
                "ambient"
                )

            else:

            # Regresar al inicio del nivel.
                jugador.reaparecer(
                nivel.JUGADOR_INICIO
                )

            # Reiniciar enemigos para evitar
            # que estén esperando al jugador.
                enemigos = crear_enemigos(
                nivel
                )

                camera.actualizar(
                jugador.rect
                )

                tiempo_ultimo_paso = (
                pygame.time.get_ticks()
                )

                cambiar_musica(
                "ambient"
                )
        elif nivel.SALIDA.colliderect(
            jugador.rect
        ):
            nivel_actual += 1

            if nivel_actual >= len(NIVELES):
                estado = "victoria_final"

                cambiar_musica(
                    "ambient"
                )

            else:
                (
                    nivel,
                    jugador,
                    enemigos,
                    orbes,
                    camera
                ) = crear_nivel(
                    nivel_actual
                )

                tiempo_ultimo_paso = 0

                cambiar_musica(
                    "ambient"
                )

                if not mostrar_transicion(
                    nivel_actual + 1,
                    nivel.NOMBRE
                ):
                    running = False

        dibujar_mundo(
            nivel_actual,
            nivel,
            jugador,
            enemigos,
            orbes,
            camera,
            orbes_recogidos
        )

    # ======================================================
    # PAUSA
    # ======================================================

    elif estado == "pausa":

        dibujar_mundo(
            nivel_actual,
            nivel,
            jugador,
            enemigos,
            orbes,
            camera,
            orbes_recogidos
        )

        pantalla_estado(
            "PAUSA",
            "Presiona P para continuar",
            BLANCO
        )

    # ======================================================
    # GAME OVER
    # ======================================================

    elif estado == "game_over":

        dibujar_mundo(
            nivel_actual,
            nivel,
            jugador,
            enemigos,
            orbes,
            camera,
            orbes_recogidos
        )

        pantalla_estado(
            "GAME OVER",
            "Presiona R para repetir el nivel",
            ROJO
        )

    # ======================================================
    # VICTORIA FINAL
    # ======================================================

    elif estado == "victoria_final":

        ventana.fill(NEGRO)

        texto_centrado(
            "ESCAPASTE",
            fuente_grande,
            VERDE,
            ALTO // 2 - 90
        )

        texto_centrado(
            "Completaste los tres niveles",
            fuente_mediana,
            BLANCO,
            ALTO // 2 - 20
        )

        texto_centrado(
            f"Orbes recogidos: {orbes_recogidos}",
            fuente_mediana,
            AZUL_CLARO,
            ALTO // 2 + 35
        )

        texto_centrado(
            "Presiona R para jugar nuevamente",
            fuente_pequena,
            GRIS_CLARO,
            ALTO // 2 + 100
        )

    pygame.display.flip()
    reloj.tick(FPS)


pygame.quit()
sys.exit()