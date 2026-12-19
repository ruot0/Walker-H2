# RC5 – FM-radio, Wi-Fi ja internetradio

Tilanne 20.12.2026 — Savustamo Lab, HIFI Walker H2 USB-C V2.3.

## Julkaisurajaus

RC4:n kehitys ja fyysinen laitekoe pidetään erillään uusista radiotoiminnoista. RC5:n tavoitteet ovat FM-radio, Wi-Fi-tuki, Wi-Fi-radio (internetradio) ja sisäisen kellon toiminta. Varsinainen RC5-integraatio aloitetaan RC4:n hyväksynnän jälkeen; FM-tutkimus voi edetä erillisenä sivuprojektina. RC6:ta ei tässä vaiheessa suunnitella. RC5 säilyttää RC4:n hyväksytyt ominaisuudet, neljä teemaa, suomenkielisyyden ja esteettömyyden. Radioasemien haku, suosikit ja RDS ovat mahdollisia kehityskohteita, eivät vielä varmennettuja ominaisuuksia.

## FM01–FM05: tutkimusnäyttö

| Vaihe | Tulos |
|---|---|
| FM01 | Rootfs-inventaario: BCM4343A1 HCD ja CYW43438 WLAN-firmware löytyivät. |
| FM02 | HiBy Playerin ELF-symbolitaulusta löytyi radio.c:n käännettyjä toimintoja ja ALSA FM -ohjausnimiä. |
| FM03 | MIPS-konekoodin purku vahvisti radiofunktiot, ALSA-mikserikutsut, PCM-äänivirran ja taustasäikeet. |
| FM04 | ALSA-asetukset löytyivät; erillistä FM-piirikohtaista asetusta ei tunnistettu. |
| FM05 PREFLIGHT | Alkuperäisen käynnistysketjun ja oletetun SD-liitospolun tunnistus. |
| FM05 RC3 CHECK | 16 raportoitua init-tiedostoa identtisiä alkuperäisen kanssa RC3 buildroot/readback/preflight-kandidaateissa. |
| FM05 FIX01–03 | QEMU-käynnistys onnistui testikopion suoritusoikeuksien korjaamisen jälkeen. BusyBox, shell, amixer, aplay ja arecord tunnistettu; amixer 1.0.26 --version palauttaa 1 ja --help 0. 20/21 tarkistettua BusyBox-appletia löytyi, timeout puuttuu. |

### Binäärihavainnot (alkuperäinen HiBy Player)

MIPS32r2, ELF32, little-endian, o32, /lib/ld.so.1. Alla olevat osoitteet kuuluvat tutkittuun alkuperäiseen binääriin; ne on varmennettava uudelleen jokaisessa RC5-kandidaatissa.

| Funktio | Osoite |
|---|---|
| radio_init | 0x00688740 |
| radio_done | 0x00688960 |
| radio_tune_freq | 0x00688ae0 |
| radio_seekup / radio_seekdown | 0x00688d20 / 0x00688da0 |
| radio_perform_search / radio_stop_search | 0x00688ea0 / 0x00688ee0 |
| radio_get_info / radio_get_freq | 0x00688f60 / 0x00689000 |
| radio_set_volume / radio_set_mute | 0x006890a0 / 0x006890e0 |
| construct_radio_alsa | 0x006895c0 |
| fm_get_control_elem_int | 0x006799c0 |

ot_device_main_init sisältää kutsun construct_radio_alsa-funktioon (0x0067d9b8). FM-koodi käyttää mixer_open-, mixer_get_ctl_by_name-, ioctl- ja mixer_close-kutsuja. PCM-alustus kokeilee 48000, 44100 ja 32000 Hz. Taajuusrajapinnan skaalaus (jako/kertolasku 10:llä) on havaittu, mutta yksiköitä ja hyväksyttyjä rajoja ei vielä varmennettu fyysisellä laitteella.

Ohjausnimet: Radio, Radio Mono, Radio Tune Frequency, Radio Frequency Spacing, Radio Frequency Border, Radio Seek Start, Radio Status, Radio Volume, Radio Mute, Radio AFC, Radio Band, Radio Seek Tune SNR Threshold, Radio Seek Tune RSSI Threshold.

Kernel 3.10.14: gzip-pakatun uImagen purku ja merkkijonotutkimus tehty. Yleistä ALSA SoC -koodia löytyy; varsinaista FM-vastaanotinajuria ei ole tunnistettu. BCM4343A1- ja CYW43438-tiedostot eivät osoita asennetun piirilevyn FM- tai Wi-Fi-toimivuutta. Bluetoothin alkuperäinen alustus käyttää HCI:tä, ttyS0:aa ja rfkill0:aa. Taajuus-, antenni-, RDS- ja äänireititystuki on vielä avoin.

## FM05-DIAG01 — seuraava toteutus

Suunniteltu RC5:n valinnainen diagnostiikka, ei vielä valmis eikä testattu. H2 on MP3-soitin, eikä käyttäjältä edellytetä laitteen terminaalia.

- Uusi käynnistyshook: /etc/init.d/S99_zz_fm_diag; alkuperäinen S99__99__end luo /tmp/start.ok.
- Diagnostiikka: /usr/bin/savustamo_fm_diag.sh.
- Oletuksena pois päältä; ehdotettu aktivointimerkki SAVUSTAMO-FM05.ENABLE muistikortilla.
- Oletettu SD-liitos /mnt/sd_0 (S91_early_mount.sh ja alkuperäinen batd-lokiviittaus). Fyysinen liitos ja laitetyyppi on varmennettava ajonaikaisesti ennen kirjoitusta; ei kirjoitusta pelkkään liitoshakemistoon.
- Raportti SAVUSTAMO-FM05-HARDWARE.txt, ei ylikirjoitusta. Ehdotettu odotus 60 s ja keruun aikaraja 30 s; toteutus ja aikavahti vielä testattava, koska BusyBox timeout puuttuu.
- Kerätään vain lukevasti ALSA-kortit, PCM, amixer controls/contents, kerneliloki, rekisteröidyt I2C-laitteet, rfkill ja mahdolliset radio-/videolaitteet. Ei aktiivista I2C-skannausta, rekisterikirjoituksia, FM-aktivointia tai mikseriarvojen muutoksia.
- Käynnistyshook ei saa pysäyttää rcS:ää. S50sys_server tyhjentää /mnt-hakemiston, joten keruu sijoitetaan myöhäiseen vaiheeseen.
- Keskeneräinen aiempi BUILD-luonnos ei ole ajettava paketti. Viimeistellään ja testataan erillinen overlay eikä muuteta RC4:ää.

## Hyväksyntäketju

1. Valmis diagnostiikka ja synteettiset regressiot: kortti puuttuu/myöhästyy, väärä liitos, vain luku, levy täynnä, irrotus, olemassa oleva raportti, rinnakkainen käynnistys, ALSA puuttuu tai jumittuu.
2. MIPS BusyBox/QEMU -koe turvallisessa testikopiossa, riippuvuudet ja suoritusbitit. Emulointi ei todista fyysistä laitetukea.
3. RC4:n fyysinen hyväksyntä, RC5:n oikean rootfs:n tunnistus ja käynnistysketjun uudelleenvertailu.
4. UBIFS/ISO takaisinluku, alkuperäisten tiedostojen ja kernelin/U-Bootin eheys, palautuspaketin tarkistus.
5. Erikseen hyväksytty fyysinen diagnostiikkakoe ja raportin analyysi. Vasta tämän jälkeen FM-ajurin, antennin ja PCM-reitin aktivointisuunnitelma.
6. Wi-Fi: piirilevy/ajuri/firmware, verkkorajapinta, yhteydenhallinta, kellon säilyvyys ja ajan synkronointi; internetradio: suoratoistoprotokollat, koodekit, TLS/varmenteet ja käyttöliittymä. Ei vielä toteutusta tai laitetodistusta.
7. RC5:n radiotoimintojen regressiot ja erillinen julkaisuhyväksyntä. Vain toimiviksi varmennetut ominaisuudet julkaistaan.

## Aineistojen jäljitettävyys

Paikalliset tutkimuspaketit Kumilaivan /varasto/h2-lab-hakemistossa (ei firmwarebinäärien julkaisua repositorioon):

| Paketti | SHA256 |
|---|---|
| FM01-INVENTAARIO-20261218-235306.zip | aca857991e10d34c2dcab6d34687b66481aae68e3e0617b5412f3d5d1541ac6b |
| FM02-RESEARCH-20261218-235504.zip | 3e47247ea16cb2938957dacc5a94a03b5571e1e1fedc14d98216f2a7afa07942 |
| FM03-DISASSEMBLY-20261218-235821.zip | 5f03730d9a0cf920a9c5eb94eb6f53e85b9a60aed8d3883a6b34ac21ac9f2dea |
| FM04-PROBE-20261219-000545.zip | eheys tarkistettu, SHA256 ei kirjattu |
| FM05-PREFLIGHT-20261219-001504.zip | 6dd5e8d7bad80751863b9ef64eb4d2ec811422fe8df98e94a1c38f59aad637b4 |
| FM05-RC3-CHECK-20261219-001813.zip | caa998429e00f7e7901a8e1ebf7599d76fce119ab1af5981c38a766a317019b2 |

RC3-vertailulevykuva (käyttäjän toimittama update.upt): SHA256 7bb7da41458cb04b4fec59802d7abbab2c747110073d646bc2d2df09d219fbf2. CT250-laboratoriossa FM05 FIX02 -testikopio, ei tuotantomuutos. FIX03:n tulokset käyttäjän terminaaliraportista.

## Tilaportit

- FM_SOFTWARE_FOUND=YES
- FM_PHYSICAL_HARDWARE_CONFIRMED=NO
- FM_DIAG_IMPLEMENTED=NO
- FM_DIAG_DEVICE_TESTED=NO
- RC5_INTEGRATED=NO
- FLASH_ALLOWED=NO (FM/RC5-kehitys)

Savustamo Lab — This is the way.
