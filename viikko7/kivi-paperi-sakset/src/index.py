from GameObject import vs_pelaaja_vs_pelaaja, vs_tekoaly, vs_parempi_tekoaly


def main():
    while True:
        print("Valitse pelataanko"
              "\n (a) Ihmistä vastaan"
              "\n (b) Tekoälyä vastaan"
              "\n (c) Parannettua tekoälyä vastaan"
              "\nMuilla valinnoilla lopetetaan"
              )

        vastaus = input()

        if vastaus.endswith("a"):
            peli = vs_pelaaja_vs_pelaaja
        elif vastaus.endswith("b"):
            peli = vs_tekoaly
        elif vastaus.endswith("c"):
            peli = vs_parempi_tekoaly
        else:
            break

        print(
            "Peli loppuu kun pelaaja antaa virheellisen siirron eli jonkun muun kuin k, p tai s"
        )
        peli()


if __name__ == "__main__":
    main()
