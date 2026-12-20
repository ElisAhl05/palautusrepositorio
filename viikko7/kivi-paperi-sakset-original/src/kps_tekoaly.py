from GameObject import GameObject
from tekoaly import Tekoaly


class KPSTekoaly(GameObject):
    def __init__(self):
        self._tekoaly = Tekoaly()

    def _toisen_siirto(self, ekan_siirto):
        res = self._tekoaly.anna_siirto()
        self._tekoaly.aseta_siirto(ekan_siirto)
        return res