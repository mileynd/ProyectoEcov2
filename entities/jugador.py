import math

import pygame

from config.settings import *
from entities.eco import Eco


class Jugador:

    def __init__(self, inicio):
        # Rectángulo invisible utilizado para las colisiones.
        self.rect = pygame.Rect(
            inicio[0],
            inicio[1],
            10,
            10
        )

        self.pos = pygame.Vector2(
            self.rect.center
        )

        self.velocidad = VELOCIDAD_JUGADOR

        # Ecos e impactos contra las paredes.
        self.ecos = []
        self.impactos = []

        # Control del pulso fuerte.
        self.ultimo_pulso = -COOLDOWN_PULSO

        # Se conserva para mantener compatibilidad
        # aunque ya no existan orbes en el juego.
        self.luz_hasta = 0

        # Sistema de vidas.
        self.vidas = VIDAS_INICIALES
        self.invulnerable_hasta = 0

    # ======================================================
    # MOVIMIENTO
    # ======================================================

    def mover(self, paredes):
        teclas = pygame.key.get_pressed()

        direccion = pygame.Vector2(0, 0)

        # Movimiento con WASD o flechas.
        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            direccion.y -= 1

        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            direccion.y += 1

        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            direccion.x -= 1

        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            direccion.x += 1

        if direccion.length_squared() == 0:
            return False

        # Evita que el movimiento diagonal sea más rápido.
        direccion = direccion.normalize()

        movimiento = direccion * self.velocidad
        posicion_anterior = self.pos.copy()

        # Movimiento separado por ejes para mejorar
        # las colisiones con las paredes.
        self._mover_eje(
            movimiento.x,
            0,
            paredes
        )

        self._mover_eje(
            0,
            movimiento.y,
            paredes
        )

        return (
            self.pos.distance_to(posicion_anterior)
            > 0
        )

    def _mover_eje(self, dx, dy, paredes):
        self.pos.x += dx
        self.pos.y += dy

        self._sincronizar_rect()

        for pared in paredes:
            if not self.rect.colliderect(pared):
                continue

            if dx > 0:
                self.rect.right = pared.left

            elif dx < 0:
                self.rect.left = pared.right

            if dy > 0:
                self.rect.bottom = pared.top

            elif dy < 0:
                self.rect.top = pared.bottom

            self.pos.update(
                self.rect.center
            )

            break

    def _sincronizar_rect(self):
        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

    # ======================================================
    # DIBUJAR JUGADOR COMO PUNTO AZUL
    # ======================================================

    def dibujar(self, ventana, camera):
        """
        Dibuja únicamente un pequeño punto azul
        con un resplandor tenue.

        El rectángulo de colisión no se muestra.
        """

        if not self.debe_dibujarse():
            return

        posicion_pantalla = camera.aplicar_punto(
            self.rect.center
        )

        x = int(posicion_pantalla[0])
        y = int(posicion_pantalla[1])

        tiempo = pygame.time.get_ticks()

        # Pulsación suave del resplandor.
        pulsacion = int(
            2 * math.sin(tiempo * 0.006)
        )

        # Superficie transparente del brillo.
        brillo = pygame.Surface(
            (60, 60),
            pygame.SRCALPHA
        )

        centro_brillo = (30, 30)

        # Sombra exterior muy tenue.
        pygame.draw.circle(
            brillo,
            (20, 90, 255, 14),
            centro_brillo,
            25 + pulsacion
        )

        # Resplandor medio.
        pygame.draw.circle(
            brillo,
            (30, 140, 255, 25),
            centro_brillo,
            17 + pulsacion
        )

        # Resplandor cercano.
        pygame.draw.circle(
            brillo,
            (60, 190, 255, 45),
            centro_brillo,
            10 + pulsacion
        )

        ventana.blit(
            brillo,
            (
                x - 30,
                y - 30
            )
        )

        # Borde celeste.
        pygame.draw.circle(
            ventana,
            (100, 210, 255),
            (x, y),
            6
        )

        # Punto azul principal.
        pygame.draw.circle(
            ventana,
            (20, 120, 255),
            (x, y),
            4
        )

        # Centro luminoso.
        pygame.draw.circle(
            ventana,
            (220, 250, 255),
            (x, y),
            2
        )

    # ======================================================
    # PULSO FUERTE
    # ======================================================

    def emitir(self):
        ahora = pygame.time.get_ticks()

        if (
            ahora - self.ultimo_pulso
            < COOLDOWN_PULSO
        ):
            return False

        self.ultimo_pulso = ahora

        self._crear_onda(
            ECO_FUERTE_CANTIDAD,
            ECO_FUERTE_VELOCIDAD,
            ECO_FUERTE_VIDA,
            ECO_FUERTE_DESGASTE
        )

        return True

    # ======================================================
    # ECO DE LOS PASOS
    # ======================================================

    def emitir_paso(self):
        self._crear_onda(
            ECO_PASO_CANTIDAD,
            ECO_PASO_VELOCIDAD,
            ECO_PASO_VIDA,
            ECO_PASO_DESGASTE
        )

    def _crear_onda(
        self,
        cantidad,
        velocidad,
        vida,
        desgaste
    ):
        espacio_disponible = (
            MAX_ECOS - len(self.ecos)
        )

        if espacio_disponible <= 0:
            return

        cantidad = min(
            cantidad,
            espacio_disponible
        )

        if cantidad <= 0:
            return

        for i in range(cantidad):
            angulo = (
                math.tau
                * i
                / cantidad
            )

            self.ecos.append(
                Eco(
                    self.rect.centerx,
                    self.rect.centery,
                    angulo,
                    velocidad,
                    vida,
                    desgaste
                )
            )

    # ======================================================
    # LUZ TEMPORAL
    # ======================================================

    def activar_luz(
        self,
        duracion=DURACION_LUZ_MS
    ):
        ahora = pygame.time.get_ticks()

        inicio = max(
            ahora,
            self.luz_hasta
        )

        self.luz_hasta = (
            inicio + duracion
        )

    def tiene_luz(self):
        return (
            pygame.time.get_ticks()
            < self.luz_hasta
        )

    def tiempo_luz_restante(self):
        restante = (
            self.luz_hasta
            - pygame.time.get_ticks()
        )

        return max(
            0,
            restante / 1000
        )

    # ======================================================
    # ACTUALIZAR ECOS Y REBOTES
    # ======================================================

    def actualizar_ecos(self, paredes, salida):
        self._actualizar_impactos()

        for eco in self.ecos[:]:
            eco.actualizar()

            if not eco.esta_vivo():
                self.ecos.remove(eco)
                continue

            punto = (
                round(eco.pos.x),
                round(eco.pos.y)
            )

            pared_impactada = None

            # Buscar la pared tocada por el eco.
            for pared in paredes:
                if pared.collidepoint(punto):
                    pared_impactada = pared
                    break

            # Rebote contra una pared.
            if pared_impactada is not None:
                self._crear_impacto(
                    eco.pos,
                    BLANCO
                )

                eco.rebotar_en_pared(
                    pared_impactada
                )

            # La salida se revela en color azul.
            elif salida.collidepoint(punto):
                self._crear_impacto(
                    eco.pos,
                    AZUL_CLARO
                )

                eco.desaparecer()

            if (
                not eco.esta_vivo()
                and eco in self.ecos
            ):
                self.ecos.remove(eco)

    # ======================================================
    # IMPACTOS DEL ECO
    # ======================================================

    def _crear_impacto(self, posicion, color):
        self.impactos.append({
            "pos": pygame.Vector2(posicion),
            "vida": 255,
            "color": color
        })

        # Evita acumular demasiados puntos.
        if len(self.impactos) > 600:
            self.impactos.pop(0)

    def _actualizar_impactos(self):
        for impacto in self.impactos[:]:
            impacto["vida"] -= 12

            if impacto["vida"] <= 0:
                self.impactos.remove(
                    impacto
                )

    # ======================================================
    # DIBUJAR ECOS
    # ======================================================

    def dibujar_ecos(self, ventana, camera):
        # Dibujar partículas del eco.
        for eco in self.ecos:
            if not eco.esta_vivo():
                continue

            intensidad = eco.intensidad()

            color = (
                intensidad,
                intensidad,
                intensidad
            )

            pygame.draw.line(
                ventana,
                color,
                camera.aplicar_punto(
                    eco.anterior
                ),
                camera.aplicar_punto(
                    eco.pos
                ),
                1
            )

            pygame.draw.circle(
                ventana,
                color,
                camera.aplicar_punto(
                    eco.pos
                ),
                2
            )

        # Dibujar impactos contra paredes.
        for impacto in self.impactos:
            intensidad = max(
                0,
                min(
                    255,
                    impacto["vida"]
                )
            )

            factor = intensidad / 255
            color_base = impacto["color"]

            color = (
                int(color_base[0] * factor),
                int(color_base[1] * factor),
                int(color_base[2] * factor)
            )

            pygame.draw.circle(
                ventana,
                color,
                camera.aplicar_punto(
                    impacto["pos"]
                ),
                3
            )

    # ======================================================
    # PULSO DISPONIBLE
    # ======================================================

    def pulso_disponible(self):
        return (
            pygame.time.get_ticks()
            - self.ultimo_pulso
            >= COOLDOWN_PULSO
        )

    # ======================================================
    # VIDAS Y DAÑO
    # ======================================================

    def recibir_dano(self):
        ahora = pygame.time.get_ticks()

        if ahora < self.invulnerable_hasta:
            return False

        self.vidas -= 1

        self.invulnerable_hasta = (
            ahora
            + INVULNERABILIDAD_MS
        )

        return True

    def esta_invulnerable(self):
        return (
            pygame.time.get_ticks()
            < self.invulnerable_hasta
        )

    def reaparecer(self, inicio):
        self.rect.topleft = inicio

        self.pos.update(
            self.rect.center
        )

        self.ecos.clear()
        self.impactos.clear()

        self.luz_hasta = 0

    def debe_dibujarse(self):
        if not self.esta_invulnerable():
            return True

        # Parpadea temporalmente después del daño.
        return (
            pygame.time.get_ticks()
            // 120
        ) % 2 == 0