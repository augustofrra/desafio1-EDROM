
LARGURA, ALTURA = 640, 480

ALTURA_PROXIMA_PX = 93.0


class InterpretadorBola:
    def __init__(self):
        self.bola_vista = False
        self.lado = 'centro'
        self.perto = False
        self.quadros_sem_bola = 0

    def processar(self, t, deteccao, x_min, y_min, x_max, y_max):
        distancia_m = None

        if deteccao:
            self.bola_vista = True
            self.quadros_sem_bola = 0

            x = (x_min + x_max) / 2
            altura = y_max - y_min

            if x < 0.4 * LARGURA:
                self.lado = 'esquerda'
            elif x > 0.6 * LARGURA:
                self.lado = 'direita'
            else:
                self.lado = 'centro'

            self.perto = altura >= ALTURA_PROXIMA_PX

            if altura > 0:
                distancia_m = (
                    -0.389884
                    + 93.092528 / altura
                    - 436.432511 / (altura ** 2)
                )

                distancia_m = max(0.0, distancia_m)

        else:
            self.quadros_sem_bola += 1

            if self.quadros_sem_bola > 20:
                self.bola_vista = False
                self.perto = False

        return {
            'bola_vista': self.bola_vista,
            'lado': self.lado,
            'perto': self.perto,
            'distancia_m': distancia_m
        }
