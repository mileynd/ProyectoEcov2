import pygame

from config.settings import *


class Enemigo:

    def __init__(
        self,
        x,
        y,
        velocidad=None
    ):
        self.pos = pygame.Vector2(
            float(x),
            float(y)
        )

        self.rect = pygame.Rect(
            0,
            0,
            RADIO_ENEMIGO * 2,
            RADIO_ENEMIGO * 2
        )

        self.rect.center = (
            round(x),
            round(y)
        )

        self.velocidad = (
            velocidad
            if velocidad is not None
            else VELOCIDAD_ENEMIGO
        )

        self.activo = False
        self.objetivo_sonido = None

        self.tiempo_ultima_deteccion = (
            -TIEMPO_PERSECUCION_ENEMIGO
        )

        self.visible_hasta = 0

    # ======================================================
    # DETECCIÓN
    # ======================================================

    def activar_si_eco_cerca(
        self,
        ecos,
        radio=RADIO_DETECCION_ENEMIGO
    ):
        ahora = pygame.time.get_ticks()

        eco_detectado = False

        for eco in ecos:
            if not eco.esta_vivo():
                continue

            if (
                self.pos.distance_to(
                    eco.pos
                ) <= radio
            ):
                self.activo = True

                self.objetivo_sonido = (
                    eco.origen.copy()
                )

                self.tiempo_ultima_deteccion = (
                    ahora
                )

                self.visible_hasta = (
                    ahora
                    + TIEMPO_VISIBLE_ENEMIGO
                )

                eco_detectado = True
                break

        if (
            not eco_detectado
            and ahora
            - self.tiempo_ultima_deteccion
            > TIEMPO_PERSECUCION_ENEMIGO
        ):
            self.activo = False
            self.objetivo_sonido = None

    # ======================================================
    # MOVIMIENTO
    # ======================================================

    def actualizar(
        self,
        jugador_pos,
        paredes,
        otros_enemigos=None
    ):
        if not self.activo:
            return

        if self.objetivo_sonido is not None:
            objetivo = self.objetivo_sonido

        else:
            objetivo = pygame.Vector2(
                jugador_pos
            )

        direccion = (
            objetivo - self.pos
        )

        if direccion.length_squared() <= 4:
            return

        direccion = direccion.normalize()

        separacion = (
            self._calcular_separacion(
                otros_enemigos
            )
        )

        direccion_final = (
            direccion
            + separacion * 1.4
        )

        if direccion_final.length_squared() > 0:
            direccion_final = (
                direccion_final.normalize()
            )

        movimiento = (
            direccion_final
            * self.velocidad
        )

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

    def _calcular_separacion(
        self,
        otros_enemigos
    ):
        fuerza = pygame.Vector2(0, 0)

        if not otros_enemigos:
            return fuerza

        for otro in otros_enemigos:
            if otro is self:
                continue

            diferencia = (
                self.pos - otro.pos
            )

            distancia = diferencia.length()

            if (
                distancia
                >= DISTANCIA_SEPARACION_ENEMIGOS
            ):
                continue

            if distancia == 0:
                diferencia = pygame.Vector2(
                    1,
                    0
                )

                distancia = 1

            intensidad = (
                DISTANCIA_SEPARACION_ENEMIGOS
                - distancia
            ) / DISTANCIA_SEPARACION_ENEMIGOS

            fuerza += (
                diferencia.normalize()
                * intensidad
            )

        return fuerza

    def _mover_eje(
        self,
        dx,
        dy,
        paredes
    ):
        anterior = self.pos.copy()

        self.pos.x += dx
        self.pos.y += dy

        self._sincronizar_rect()

        if any(
            self.rect.colliderect(pared)
            for pared in paredes
        ):
            self.pos = anterior
            self._sincronizar_rect()

    def _sincronizar_rect(self):
        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

    # ======================================================
    # DIBUJO
    # ======================================================

    def dibujar(
        self,
        ventana,
        camera,
        forzar_visible=False
    ):
        ahora = pygame.time.get_ticks()

        if (
            not forzar_visible
            and ahora > self.visible_hasta
        ):
            return

        centro = camera.aplicar_punto(
            self.pos
        )

        color_centro = (
            ROJO
            if forzar_visible
            else ROJO_OSCURO
        )

        pygame.draw.circle(
            ventana,
            color_centro,
            centro,
            RADIO_ENEMIGO
        )

        pygame.draw.circle(
            ventana,
            ROJO,
            centro,
            RADIO_ENEMIGO,
            1
        )

        pygame.draw.circle(
            ventana,
            BLANCO,
            (
                centro[0] - 2,
                centro[1] - 1
            ),
            1
        )

        pygame.draw.circle(
            ventana,
            BLANCO,
            (
                centro[0] + 2,
                centro[1] - 1
            ),
            1
        )

    def colision_jugador(
        self,
        jugador_pos
    ):
        return (
            self.pos.distance_to(
                pygame.Vector2(
                    jugador_pos
                )
            )
            < RADIO_ENEMIGO
            + RADIO_JUGADOR
            + 2
        )