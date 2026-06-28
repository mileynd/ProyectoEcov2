import math

import pygame

from config.settings import *
from entities.eco import Eco


class Jugador:

    def __init__(
        self,
        inicio=(167, 1167)
    ):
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

        self.ecos = []
        self.impactos = []

        self.ultimo_pulso = (
            -COOLDOWN_PULSO
        )

        # Momento hasta el cual permanece activa la luz.
        self.luz_hasta = 0
    # Sistema de vidas
        self.vidas = VIDAS_INICIALES
        self.invulnerable_hasta = 0
    # ======================================================
    # MOVIMIENTO
    # ======================================================

    def mover(self, paredes):
        teclas = pygame.key.get_pressed()

        direccion = pygame.Vector2(0, 0)

        if teclas[pygame.K_w]:
            direccion.y -= 1

        if teclas[pygame.K_s]:
            direccion.y += 1

        if teclas[pygame.K_a]:
            direccion.x -= 1

        if teclas[pygame.K_d]:
            direccion.x += 1

        if direccion.length_squared() == 0:
            return False

        direccion = direccion.normalize()

        movimiento = (
            direccion
            * self.velocidad
        )

        posicion_anterior = self.pos.copy()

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
            self.pos.distance_to(
                posicion_anterior
            ) > 0
        )

    def _mover_eje(
        self,
        dx,
        dy,
        paredes
    ):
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
        espacio = (
            MAX_ECOS
            - len(self.ecos)
        )

        if espacio <= 0:
            return

        cantidad = min(
            cantidad,
            espacio
        )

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

        # Si ya tenía luz, se agregan más segundos.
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
    # ACTUALIZAR ECOS
    # ======================================================

    def actualizar_ecos(
        self,
        paredes,
        salida
    ):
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

            for pared in paredes:
                if pared.collidepoint(punto):
                    pared_impactada = pared
                    break

            if pared_impactada is not None:
                self._crear_impacto(
                    eco.pos,
                    BLANCO
                )

                eco.desaparecer()

            elif salida.collidepoint(punto):
                self._crear_impacto(
                    eco.pos,
                    AZUL_CLARO
                )

                eco.desaparecer()

            if not eco.esta_vivo():
                self.ecos.remove(eco)

    # ======================================================
    # IMPACTOS
    # ======================================================

    def _crear_impacto(
        self,
        posicion,
        color
    ):
        self.impactos.append({
            "pos": pygame.Vector2(posicion),
            "vida": 255,
            "color": color
        })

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

    def dibujar_ecos(
        self,
        ventana,
        camera
    ):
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

        for impacto in self.impactos:
            intensidad = max(
                0,
                min(
                    255,
                    impacto["vida"]
                )
            )

            factor = (
                intensidad / 255
            )

            color_base = (
                impacto["color"]
            )

            color = (
                int(
                    color_base[0]
                    * factor
                ),
                int(
                    color_base[1]
                    * factor
                ),
                int(
                    color_base[2]
                    * factor
                )
            )

            pygame.draw.circle(
                ventana,
                color,
                camera.aplicar_punto(
                    impacto["pos"]
                ),
                3
            )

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
        """
        Reduce una vida solamente si el jugador
        no está dentro del tiempo de invulnerabilidad.
        """

        ahora = pygame.time.get_ticks()

        if ahora < self.invulnerable_hasta:
            return False

        self.vidas -= 1

        self.invulnerable_hasta = (
            ahora + INVULNERABILIDAD_MS
        )

        return True

    def esta_invulnerable(self):
        return (
            pygame.time.get_ticks()
            < self.invulnerable_hasta
        )

    def reaparecer(self, inicio):
        """
        Devuelve al jugador a la posición inicial del nivel.
        """

        self.rect.topleft = inicio

        self.pos.update(
            self.rect.center
        )

        self.ecos.clear()
        self.impactos.clear()

        self.luz_hasta = 0

    def debe_dibujarse(self):
        """
        Hace parpadear al jugador mientras está invulnerable.
        """

        if not self.esta_invulnerable():
            return True

        return (
            pygame.time.get_ticks() // 120
        ) % 2 == 0
    # ======================================================
# VIDAS Y DAÑO
# ======================================================

def recibir_dano(self):
    """
    Reduce una vida.

    Retorna True cuando el daño fue aplicado.
    Retorna False si el jugador todavía era invulnerable.
    """

    ahora = pygame.time.get_ticks()

    if ahora < self.invulnerable_hasta:
        return False

    self.vidas -= 1

    self.invulnerable_hasta = (
        ahora + INVULNERABILIDAD_MS
    )

    return True


def esta_invulnerable(self):
    return (
        pygame.time.get_ticks()
        < self.invulnerable_hasta
    )


def reaparecer(self, inicio):
    """
    Coloca nuevamente al jugador al inicio del nivel.
    """

    self.rect.topleft = inicio

    self.pos.update(
        self.rect.center
    )

    self.ecos.clear()
    self.impactos.clear()

    # La luz se pierde cuando el jugador recibe daño.
    self.luz_hasta = 0
    self.vidas = VIDAS_INICIALES
    self.invulnerable_hasta = 0

def debe_dibujarse(self):
    """
    Hace que el jugador parpadee mientras es invulnerable.
    """

    if not self.esta_invulnerable():
        return True

    return (
        pygame.time.get_ticks() // 120
    ) % 2 == 0