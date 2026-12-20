from tuomari import Tuomari

class GameObject:
    def pelaa(self):
        tuomari = Tuomari()

        ekan_siirto = self._ensimmasen_siirto()
        tokan_siirto = self._toisen_siirto(ekan_siirto)

        print(f"Tietokone valitsi: {tokan_siirto}")

        while self._onko_ok_siirto(ekan_siirto) and self._onko_ok_siirto(tokan_siirto):
            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

            voittaja = tuomari.voittaja()
            if voittaja is not None:
                pelaaja = "Ensimmäinen pelaaja" if voittaja == 1 else "Toinen pelaaja"
                print(f"{pelaaja} voitti pelin!")
                break

            ekan_siirto = self._ensimmasen_siirto()
            tokan_siirto = self._toisen_siirto(ekan_siirto)
            print(f"Tietokone valitsi: {tokan_siirto}")

        print("Kiitos!")
        print(tuomari)

    def _ensimmasen_siirto(self):
        return input("Ensimmäisen pelaajan siirto: ")

    def _toisen_siirto(self, ekan_siirto):
        raise Exception("Tämä metodi pitää korvata aliluokassa")

    def _onko_ok_siirto(self, siirto):
        return siirto == "k" or siirto == "p" or siirto == "s"

import kps_parempi_tekoaly
import kps_pelaaja_vs_pelaaja
import kps_tekoaly

def vs_pelaaja_vs_pelaaja():
    peli = kps_pelaaja_vs_pelaaja.KPSPelaajaVsPelaaja()
    peli.pelaa()

def vs_tekoaly():
    peli = kps_tekoaly.KPSTekoaly()
    peli.pelaa()

def vs_parempi_tekoaly():
    peli = kps_parempi_tekoaly.KPSParempiTekoaly()
    peli.pelaa()
