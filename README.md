# HIFI WALKER H2 — Savustamo Mod

| Päävalikko | Levyarkisto |
| :---: | :---: |
| ![RC3-päävalikko](screenshots/rc3-main-menu.webp) | ![RC3-levyarkisto](screenshots/rc3-music-library.webp) |
| **Soittosäädöt** | **Soittosäädöt (jatkuu)** |
| ![RC3-soittosäädöt](screenshots/rc3-playback-settings.webp) | ![RC3-soittosäädöt, jatkuu](screenshots/rc3-playback-settings-continued.webp) |
| **Konehuone** | **Konehuone (jatkuu)** |
| ![RC3-konehuone](screenshots/rc3-system-settings.webp) | ![RC3-konehuone, jatkuu](screenshots/rc3-system-settings-continued.webp) |

*Aitoja valokuvia RC3:sta fyysisellä H2-soittimella. Näyttö on rajattu, suoristettu ja värikorjattu; käyttöliittymää ei ole piirretty uudelleen.*


Savustamo Labin H2-modi on fyysisen musiikkisoittimen käyttöliittymän uudistus. Tavoitteena on selkeä, luettava ja teeman mukaan yhtenäinen käyttöliittymä, suomenkieliset valikot sekä alkuperäisen soittimen toiminnan säilyttäminen.

## RC3 – laitteella toimivaksi todettu

- Neljä teemaa: Classic UI, Savustamo HiFi, Savustamo Studio ja Savustamo High Contrast (HC).
- Tumma, teeman mukaan vaihtuva päävalikko, listat, valintavärit ja yläpalkki. HiFi-teemassa kullan ja meripihkan sävyt.
- Suomenkielisiä valikoita, mm. Levyarkisto, Varasto, Soittosäädöt ja Konehuone.
- Kolme nykyistä fonttikokoa; listatekstin peruskoko suurennettu 16:sta 18:aan.
- Soittonäkymässä kappaletiedot, albumikuva silloin kun sellainen on, suurempi otsikko kuvan puuttuessa, kappalelaskuri, koodekki, bittinopeus, näytteenottotaajuus, etenemispalkki sekä kulunut ja jäljellä oleva aika.
- Äänenvoimakkuuden, Bluetoothin, toiston ja akun alkuperäiset yläpalkin ilmaisimet säilytetty.

RC3 on käynnistynyt ja ollut käyttökelpoinen käyttäjän H2 USB-C V2.3 -soittimessa. Suomenkielisen käyttöliittymän toiminta on havaittu laitteella. Kaikkia laiteversioita tai toimintoja ei ole kattavasti testattu.

## RC4 – kehityksessä

Seuraava versio viimeistelee RC3:n käyttöliittymää ja tutkii uusia toimintoja.

| Muutos | Tila |
| --- | --- |
| Soittolistat päävalikkoon | Kehityskandidaatti, paikalliset rajatut MIPS-kokeet |
| Parhaat palat → Suosikit | Kehityskandidaatti |
| Toiston tilatekstit suomeksi | Kehityskandidaatti |
| Kappaleen nimi hieman suuremmaksi ilman kansikuvaa | Kehityskandidaatti, kolme fonttitilaa (20/22/24) |
| Soittolistojen luonti, nimeäminen, poisto ja kappaleiden hallinta | Paikallinen toiminnallinen testimalli, ei laiteintegraatiota |
| Yksittäisen kappaleen siirtäminen kansiosta toiseen | Eristetty tiedostotason testimalli, ei laiteintegraatiota |
| Elävä 10-kaistainen spektrinäyttö | PCM/FFT-testimalli, ei vielä kytketty soittimen äänivirtaan |

Suunniteltu spektrinäyttö käyttää teeman korosteväriä ja toistonäkymän tyhjää tilaa. Tarkoitus on näyttää musiikin todelliset taajuusalueet, ei satunnaista animaatiota. Albumikuva, sanat ja valikot eivät saa peittyä.

RC4 ei ole asennusvalmis. QEMU-ajot, paketin readback-tarkistukset ja fyysinen laitekoe ovat vielä tekemättä.

## RC5 – FM-radio, Wi-Fi ja internetradio

RC5:n tavoitteena ovat FM-radio, Wi-Fi-tuki, Wi-Fi-radio (internetradio) sekä sisäisen kellon toiminta. RC4 hyväksytään ensin fyysisellä laitteella; FM-tutkimus etenee erillisenä sivuprojektina.

- Alkuperäisen HiBy Playerin FM-toiminnot ja ALSA-ohjausrajapinta on tunnistettu MIPS-konekoodista.
- RC3:n BusyBox ja ALSA-työkalut käynnistyvät QEMU-testikopiossa. FM05-laitteistodiagnostiikka on vielä kesken.
- Fyysisen FM-vastaanottimen, Wi-Fi-yhteyden ja radioiden äänireitin toimivuutta ei ole varmennettu.
- RC5:n julkaisuun hyväksytään vain toimiviksi testatut ominaisuudet. RC4:ään ei lisätä FM-kokeiluja.

[Tarkempi RC5-radiokehityksen tilanne, tutkimustulokset ja hyväksyntäketju](docs/RC5_RADIO_DEVELOPMENT.md).

## Tekniset tarkistukset

RC3:n kehityksessä on käytetty MIPS32r2 little-endian -käskyjen rajattua emulointia, QEMU MIPS -osajärjestelmäkokeita sekä UBIFS- ja ISO-kuvien offline-varmennusta.

- 2 514 tiedostojärjestelmän polkua tarkistettu, 1 954 tavallista tiedostoa luettu takaisin.
- 29 646 UBIFS-solmun CRC-tarkistusta.
- Kernel, U-Boot, tuotteen asetukset, versiotiedot ja ISO:n rakenne säilytetty.
- Dynaamisen lataajan kahdeksan riippuvuutta varmennettu.
- Alkuperäisiä tiedostojärjestelmän polkuja ei poistettu.

Lisätietoja: [tekninen varmennus](docs/VALIDATION.md) ja [vain luku -tarkastustyökalu](tools/inspect_firmware.py).

## Turvallisuus

Tämä repository sisältää modin dokumentaatiota ja tarkastustyökaluja, ei asennettavaa firmwarekuvaa. Tarkastustyökalu lukee paikallisen V2.3-päivitystiedoston ja tarvittaessa purkaa siitä UBIFS-alueen uuteen hakemistoon. Se ei päivitä soitinta tai muuta alkuperäistä tiedostoa.

Fyysisen laitteen päivitys ei ole riskitön. Kehitysversioita ei tule asentaa ennen erillistä testausta ja hyväksyntää.

**Savustamo Lab — This is the way.**
