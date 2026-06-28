import math

import pygame


class Eco:
    """Partícula utilizada para representar una onda sonora."""

    def __init__(
        self,
        x,
        y,
        angulo,
        velocidad=6,
        vida_inicial=255,
        desgaste=4
    ):
        self.pos = pygame.Vector2(
            float(x),
            float(y)
        )

        self.anterior = self.pos.copy()
        self.origen = self.pos.copy()

        self.velocidad = float(velocidad)

        self.vel = pygame.Vector2(
            math.cos(angulo),
            math.sin(angulo)
        ) * self.velocidad

        self.vida = float(vida_inicial)
        self.desgaste = float(desgaste)

        self.distancia_recorrida = 0
        self.activo = True

    def actualizar(self):
        if not self.activo:
            return

        self.anterior = self.pos.copy()

        self.pos += self.vel

        self.distancia_recorrida += (
            self.vel.length()
        )

        self.vida -= self.desgaste

        if self.vida <= 0:
            self.desaparecer()

    def desaparecer(self):
        self.vida = 0
        self.activo = False

    def intensidad(self):
        return max(
            0,
            min(255, int(self.vida))
        )

    def esta_vivo(self):
        return (
            self.activo
            and self.vida > 0
        )