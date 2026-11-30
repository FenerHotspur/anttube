# 📺 AntTube

**Retro-TV til iPad, browser og Android TV** – tænd, zap og læn dig tilbage.

AntTube gør YouTube, dansk live-TV, radio og dine egne IPTV-lister til ét klassisk fjernsyn med kanalnumre, programguide, Tekst-TV-menu og ægte retro-billedfiltre. Ingen algoritme-feed, ingen Shorts – bare kanaler, der kører.

### ▶ [Åbn AntTube Web](https://fenerhotspur.github.io/anttube/)  ·  ⬇ [Hent Android-APK (zip)](https://fenerhotspur.github.io/anttube/download/AntTube-Android.zip)

---

## Hvad kan den?

- **Faste kanalnumre** – AntTube Mix på 1, Retro Arkiv fra 10, Dansk YouTube fra 30, Tema & Norden fra 50, Live TV fra 100, Radio fra 180 og IPTV fra 400.
- **Dansk YouTube** – kuraterede kanaler med danske youtubere, komik og talkshows, sport, skønhed, ASMR, svensk og norsk.
- **Tekst-TV-menu** – naviger med sidenumre (100 indeks, 200 kanaler, 300 værktøjer, 700 indstillinger) – eller skift til den klassiske menu.
- **Retro-filtre** – CRT, VHS, sort/hvid, kabel-TV og Super 8; kan sættes globalt eller pr. kanal.
- **IPTV** – tilføj dine egne M3U-lister og XMLTV-programguide (kun lovlige kilder).
- **Afspil nu, billede-i-billede, historik og favoritter.**
- **Godnat-timer og AntTube Wrapped** – din egen seerstatistik.

## Tre udgaver

| Udgave | Til | Hent |
|---|---|---|
| **AntTube Web** | iPad, iPhone, computer – i browseren | [fenerhotspur.github.io/anttube](https://fenerhotspur.github.io/anttube/) |
| **Danish AntTube v4.4** | Android TV / Google TV / TV-boks | i [zip-filen](https://fenerhotspur.github.io/anttube/download/AntTube-Android.zip) |
| **AntTube Remote v1.7** | Android-telefon som fjernbetjening | i [zip-filen](https://fenerhotspur.github.io/anttube/download/AntTube-Android.zip) |

## Brug på iPad

1. Åbn linket i Safari.
2. Tryk **Del → Føj til hjemmeskærm** – så åbner AntTube i fuld skærm som en app.
3. Tryk **▶ TRYK FOR AT TÆNDE**.
4. Swipe **◄ ►** for at skifte kanal, swipe **ned** for menuen, tryk på skærmen for knapperne.

På en computer virker tastaturet også: piletaster, Enter, `O` (menu), `G` (guide), `I` (info), `M` (lyd), `V` (filter), tal for kanalnumre.

## Installér på Android TV

Pak zip-filen ud og følg `INSTALLATION.txt`. Kort fortalt: tillad "Ukendte kilder" på TV-boksen og installér `DanishAntTube-v4.4.apk`. Telefon-appen `AntTubeRemote-v1.7.apk` forbindes over samme wifi med en kode, som vises på TV'et.

## Godt at vide

- Web-udgaven kan ikke selv hente nye YouTube-videoer (browserens sikkerhed forhindrer det) – listerne opdateres, når der lægges en ny version op. TV-appen opdaterer selv.
- Nogle live-streams sendes kun over `http` og kan derfor ikke afspilles i browseren.
- Plex-login og IPTV-lister gemmes kun lokalt på din enhed – intet sendes hertil.
- GitHub-udgaverne er uden Erotik-sektionen.
- AntTube bruger kun offentlige, lovlige kilder: YouTube-indlejring, åbne live-streams og dine egne lister.

## Filer

```
index.html            selve appen (én fil)
yt.html               YouTube-afspiller
hls.min.js            afspiller til live-streams (hls.js)
manifest.webmanifest  "Føj til hjemmeskærm"
fonts/                DSEG7-skrifttype (OFL-licens)
download/             Android-APK'er som zip
```

---

Lavet af **SefBlood** i København · 🇩🇰
