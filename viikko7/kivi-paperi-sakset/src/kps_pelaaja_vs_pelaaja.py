from GameObject import GameObject


class KPSPelaajaVsPelaaja(GameObject):
    def _toisen_siirto(self, ekan_siirto):
        return input("Toisen pelaajan siirto: ")