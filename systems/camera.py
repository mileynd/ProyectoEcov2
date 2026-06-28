import pygame

from config.settings import (
    ANCHO,
    ALTO,
    MAPA_ANCHO,
    MAPA_ALTO
)


class Camera:
    """Cámara que sigue al jugador sin salir del mapa."""

    def __init__(
        self,
        mapa_ancho=MAPA_ANCHO,
        mapa_alto=MAPA_ALTO
    ):
        self.mapa_ancho = mapa_ancho
        self.mapa_alto = mapa_alto

        self.offset = pygame.Vector2(0, 0)

    def actualizar(self, rectangulo):
        objetivo_x = (
            rectangulo.centerx
            - ANCHO / 2
        )

        objetivo_y = (
            rectangulo.centery
            - ALTO / 2
        )

        limite_x = max(
            0,
            self.mapa_ancho - ANCHO
        )

        limite_y = max(
            0,
            self.mapa_alto - ALTO
        )

        self.offset.x = max(
            0,
            min(objetivo_x, limite_x)
        )

        self.offset.y = max(
            0,
            min(objetivo_y, limite_y)
        )

    def aplicar_rect(self, rectangulo):
        """Convierte un rectángulo del mapa a la pantalla."""

        return rectangulo.move(
            -round(self.offset.x),
            -round(self.offset.y)
        )

    def aplicar_punto(self, punto):
        """Convierte un punto del mapa a la pantalla."""

        return (
            round(punto[0] - self.offset.x),
            round(punto[1] - self.offset.y)
        )

    def reiniciar(self):
        self.offset.update(0, 0)