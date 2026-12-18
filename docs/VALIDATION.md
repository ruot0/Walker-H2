# Savustamo Mod — tekninen varmennus

## RC3 (18.12.2026)

Kohde: HIFI WALKER H2 USB-C, firmware V2.3, MIPS32r2 little-endian.

### Käyttöliittymä ja rajatut testit

- Päävalikon paletti sidottu neljään teemaan.
- 128 PNG-resurssia tarkistettu ja vaihdettu; neljä config.ini-tiedostoa päivitetty.
- Kolme nykyistä fonttitilaa säilytetty.
- 36 rajattua MIPS-käskysanan muutosta RC3:n edeltävään toimivaan kandidaattilayoutiin. RC3:n muutoksissa ei lisätty ELF-segmenttiä.
- Paikallinen rajattu MIPS-käskytulkki: 288 valikkotarkistusta ja 72 soittonäkymän regressiotarkistusta; jälkimmäisessä kahdeksan vertailukehystä vastasivat toisiaan pikseleittäin.
- QEMU MIPS -osajärjestelmien testit ja erilliset fixture-kokeet kuuluvat rakennusketjuun. Ne eivät vastaa koko laitteen käynnistystä.

### Offline-pakettivarmennus

| Tarkistus | Tulos |
| --- | ---: |
| Polut vertailupohjassa | 2 128 |
| Polut RC3:ssa | 2 514 |
| Lisätyt polut | 386 |
| Muuttuneet polut | 227 |
| Poistetut polut | 0 |
| Metatiedot varmennetuissa poluissa | 2 514 |
| Tavalliset tiedostot readbackissä | 1 954 |
| UBIFS-solmujen CRC | 29 646 |
| UBIFS-alueen enimmäiskoko | 58 662 912 B |
| Rakennettu UBIFS | 57 266 176 B |
| Jäljellä alueesta | 1 396 736 B |
| ISO-tiedoston koko | 61 779 968 B |

- Raaka UBIFS luettu takaisin riippumattomalla lukijalla ja tiedostojärjestelmän sisältö/metatiedot verrattu.
- Uudelleenrakennus säilytti levykuvan alkuperäiset ISO-alueet, kernelin, U-Bootin, versiotiedot ja product_config-asetukset.
- LZO oletuspakkauksena, zlib myös käytössä osassa datasolmuja. Kernelin zlib-tuki tarkistettu staattisesti; tämä ei yksin todista kaikkia kernelin ajonaikaisia ominaisuuksia.
- Kahdeksan dynaamisen lataajan kirjasto-/tulkkiriippuvuutta vastasivat vertailuja paketista puretussa ympäristössä.
- SHA-256 varmennettu pakettivaiheessa, preflightissä ja kokeellisen asennuksen valmistelussa.
- Palautuskuvan tarkistussumma varmennettu.

RC3-koekuvan SHA-256:
`7bb7da41458cb04b4fec59802d7abbab2c747110073d646bc2d2df09d219fbf2`

RC3-soitinbinäärin SHA-256:
`218f75c9845b6c909d208f5fa327cc2278d7d6b6eeeb37b93d651fce02e68d42`

Tulos: offline-build ja preflight PASS. Käyttäjä raportoi laitteelle asennetun RC3:n toimivan ja käyttöliittymän näyttävän hyvältä. Koko soittimen QEMU-runtime, pitkäkestoinen toisto sekä kaikki laite- ja toimintoyhdistelmät eivät ole kattavasti varmennettuja.

### Purku ja tutkiminen

Kehitystyössä päivityskuvan ISO-sisältö purettiin xorriso-työkalulla uuteen hakemistoon. Kuvan system.ubi sisältää tässä V2.3-formaatissa raakaa UBIFS-dataa (ei tavallista UBI EC/VID -kuorta). UBIFS:n indeksi tarkistettiin ja tiedostot purettiin erilliseen hakemistoon. ELF ja MIPS-käskyt tutkittiin readelf- ja mipsel-linux-gnu-objdump-työkaluilla.

Julkinen tarkastustyökalu toteuttaa tästä putkesta vain luku -vaiheen varmennetulle V2.3-kuvalle. Se ei sisällä päivitys- tai uudelleenpakkaustoimintoa.

Aja tarkastus normaalikäyttäjänä. Varaa purulle oma uusi hakemisto:

```bash
python3 tools/inspect_firmware.py /path/to/update.upt --export extracted
```

Työkalu käyttää vain Pythonin vakiokirjastoa. Se tarkistaa koko päivityskuvan SHA-256:n, ISO-tunnisteen, UBIFS-alueen SHA-256:n, manifestin MD5:n ja 28 701 common-header-solmun CRC:n. LPT-alueen kahta LEB:iä ei tulkita common-header-solmuina. Tarkastuskoodi testattiin paikallisesti täsmäävällä V2.3-kuvalla; myös muutetun kuvan ja olemassa olevan vientihakemiston hylkäys testattiin.

Kehityksessä käytetty tiedostojen avaustapa, erillisessä hakemistossa (xorriso ja ubi_reader asennettu):

```bash
xorriso -osirrox on -indev /path/to/update.upt -extract / iso-extracted
python3 - <<'PYCODE'
from pathlib import Path
from ubireader.ubifs import ubifs
from ubireader.ubi_io import ubi_file
from ubireader.ubifs.output import extract_files

dest = Path("rootfs-extracted")
dest.mkdir(exist_ok=False)
fs = ubifs(ubi_file("extracted/system.ubi", 126976))
extract_files(fs, str(dest))
PYCODE
readelf -h -l rootfs-extracted/usr/bin/hiby_player
mipsel-linux-gnu-objdump -d rootfs-extracted/usr/bin/hiby_player > player-disassembly.txt
```

Purku ja disassembly ovat offline-toimia; purettuja ohjelmia ei ajeta. Ulkoiset purkutyökalut ajettiin aiemmin kehitysympäristössä, mutta yllä olevaa koottua ohje-esimerkkiä ei ajettu uudelleen tässä paikallisessa ympäristössä.


## RC4 (18.12.2026) — paikallinen kehityskandidaatti

- 15 rajattua MIPS-käskysanan muutosta RC3:een; 1 068 tavua lisätty olemassa olevaan segmenttiin.
- 154 valikon/kielitilan MIPS-fixture-tarkistusta, 139 geometria-/fonttitarkistusta, 400 valikkotarkistusta, 36 statuspikselitarkistusta ja 72 playback-regressiotarkistusta.
- Muut paikalliset rajatut tarkistukset: kieli 418, teema 3 302, fontti 1 940, paletti 429.
- Spektrimallissa 10 synteettistä testiääntä ja 2 457 755 assertion-tarkistusta; suuri osa on yksittäisten pikselien rajatarkistuksia, ei erillisiä toiminnallisuustestejä. Algoritmi käyttää PCM-näytteitä. Todellisen äänipolun liitäntä puuttuu.
- Soittolistojen transaktiomallissa kuusi paikallista unittest-tapausta läpäisty. Soittimen tietokannan integrointi puuttuu.
- Yhdeksän verrattua audio- ja soittolistatoimintoa säilyi muuttumattomana.

Rajatut testit eivät osoita uuden käyttöliittymän toimivuutta fyysisellä laitteella. RC4:n QEMU, offline-UBIFS/ISO-paketointi ja laitetestaus odottavat.

```text
RC4_LOCAL_DEVELOPMENT=PASS
RC4_QEMU_RUNTIME=NOT_TESTED
RC4_FULL_PLAYER_RUNTIME=NOT_TESTED
RC4_PHYSICAL_DEVICE=NOT_TESTED
FLASH_ALLOWED=NO
```
