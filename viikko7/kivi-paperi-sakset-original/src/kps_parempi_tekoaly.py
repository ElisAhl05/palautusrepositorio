from GameObject import GameObject
from tekoaly_parannettu import TekoalyParannettu


class KPSParempiTekoaly(GameObject):
    def __init__(self):
        self._tekoaly = TekoalyParannettu(10)

    def _toisen_siirto(self, ekan_siirto):
        res = self._tekoaly.anna_siirto()
        self._tekoaly.aseta_siirto(ekan_siirto)
        return res