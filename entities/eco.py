import math
import pygame


class Eco:

    def __init__(
        self,
        x,
        y,
        angulo,
        velocidad,
        vida,
        desgaste
    ):
        # Posición actual y posición anterior.
        self.pos = pygame.Vector2(x, y)

        # Lugar donde nació el eco.
        # Los enemigos usan esta posición para saber
        # desde dónde se produjo el sonido.
        self.origen = self.pos.copy()

        # Posición anterior, necesaria para calcular el rebote.
        self.anterior = self.pos.copy()

        # Dirección y velocidad de la partícula.
        self.vel = pygame.Vector2(
            math.cos(angulo),
            math.sin(angulo)
        ) * velocidad

        self.vida = vida
        self.vida_inicial = max(1, vida)
        self.desgaste = desgaste

        self.activo = True
        self.distancia_recorrida = 0

        # Cada partícula podrá rebotar una sola vez.
        self.rebotes = 0
        self.max_rebotes = 1

    # ======================================================
    # ACTUALIZAR
    # ======================================================

    def actualizar(self):
        if not self.activo:
            return

        # Guardamos desde dónde venía la partícula.
        self.anterior = self.pos.copy()

        desplazamiento = self.vel.copy()

        self.pos += desplazamiento
        self.distancia_recorrida += desplazamiento.length()

        self.vida -= self.desgaste

        if self.vida <= 0:
            self.desaparecer()

    # ======================================================
    # REBOTAR CONTRA UNA PARED
    # ======================================================

    def rebotar_en_pared(self, pared):
        """
        Cambia la dirección del eco al tocar una pared.
        Solo permite un rebote.
        """

        # Si ya rebotó antes, desaparece.
        if self.rebotes >= self.max_rebotes:
            self.desaparecer()
            return

        # Comprobar desde qué lado llegó a la pared.
        venia_horizontalmente = (
            self.anterior.x < pared.left
            or self.anterior.x > pared.right
        )

        venia_verticalmente = (
            self.anterior.y < pared.top
            or self.anterior.y > pared.bottom
        )

        # Chocó contra el lado izquierdo o derecho.
        if venia_horizontalmente:
            self.vel.x *= -1

        # Chocó contra la parte superior o inferior.
        if venia_verticalmente:
            self.vel.y *= -1

        # En caso de tocar directamente una esquina.
        if (
            not venia_horizontalmente
            and not venia_verticalmente
        ):
            self.vel.x *= -1
            self.vel.y *= -1

        # Regresar a la posición anterior para evitar
        # que la partícula quede dentro de la pared.
        self.pos = self.anterior.copy()

        self.rebotes += 1

        # Después del rebote pierde intensidad.
        self.vida *= 0.55

        if self.vida <= 0:
            self.desaparecer()

    # ======================================================
    # ESTADO DEL ECO
    # ======================================================

    def intensidad(self):
        porcentaje = self.vida / self.vida_inicial

        porcentaje = max(
            0.0,
            min(1.0, porcentaje)
        )

        return int(255 * porcentaje)

    def reducir_vida(self, cantidad):
        self.vida -= cantidad

        if self.vida <= 0:
            self.desaparecer()

    def desaparecer(self):
        self.vida = 0
        self.activo = False

    def esta_vivo(self):
        return self.activo and self.vida > 0