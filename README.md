# Mariahoek – FreeCAD-model

<a href="https://nelleke-3d-modelleke.github.io/mariahoek/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/mariahoek/)**

![mariahoek](renders/geheel.png)

Mariahoek, het hoekpand van de Steenbergsestraat en de Lievevrouwestraat in Bergen op Zoom (Steenbergsestraat 1, rijksmonument 517146), uit 1900 naar ontwerp van architect C.P. van Genk. Het model toont de buitenkant: de gevels met witte banden en balkons, de erker met torenspits, de daken, de topgevel, de dakkapel en de muurreclame van Simon de Wit. Het interieur zit er niet in.

- `model/Mariahoek.FCStd` – mm, x = oost, y = noord, z = 0 = NAP +7.17 m, oorsprong = hart van de BAG-omtrek.
- `scripts/`: `bouw.sh`, `inkleuren.py`, `renders.sh`.

## Bronnen
Foto's uit 1978 en 1996 (Rijksdienst voor het Cultureel Erfgoed) en 2010 (Michiel1972) via Wikimedia Commons, een foto van de muurreclame uit 2023 op bergenopzoom.nu, een foto van de achterkant, het Rijksmonumentenregister, een artikel van Erfgoed Brabant, laserhoogtes (AHN), luchtfoto's en de BAG. De volledige lijst met makers, licenties en ophaaldatum staat in [`referentie/RECHTEN.md`](referentie/RECHTEN.md).

## Maten
- Omtrek uit de BAG; nokken en goten uit de laserhoogte.
- Gevelindeling, lijsten, bogen, ramen, erker, balkons en spits teruggerekend uit de foto's van 1996 en 2010, ongeveer 5 tot 10 cm nauwkeurig.
- Dakkapel, noordkant en muurreclame ook uit de foto van 2023. De letters van de reclame zijn over de foto heen getekend.

## Aangenomen
- Diepte van de torenspits: beide foto’s van de hoek zijn bijna uit dezelfde richting genomen. De erker is ongeveer 1,05 m diep, afgelezen van de foto uit 2023.
- De deurnis aan de Steenbergsestraat: deur en treden staan op geen enkele foto.
- De achterkant (liftschacht met gele beplating, bordes, kleine schoorsteen, regenpijpen) is overgenomen van één foto vanaf het westen, de hoogtes zijn gecontroleerd met de laserhoogtes. Wat lager zit dan ongeveer 10 m is niet te zien en dus aangenomen.
- De plaats van enkele schoorstenen, dakramen en pijpen komt van de luchtfoto.
- Fijne vormen van het snijwerk aan consoles en balkonhekken zijn naar de foto's getekend, niet ingemeten.
- Weggelaten: zonneschermen, terras, kabels, kerstversiering en winkelopschriften.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's van Beeldmateriaal.nl via PDOK (CC BY 4.0, uitsnede) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI). Foto's van anderen zijn niet opgenomen.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/mariahoek/) bij. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling). Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
