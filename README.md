# Azeroth česky: Auctionator

Samostatný český překlad [Auctionatoru](https://www.curseforge.com/wow/addons/auctionator), spravovaný projektem [Azeroth česky](https://github.com/No898/azeroth-cesky).

**Verze `0.1.8` pro WoW: Forever 1.60.1 a Auctionator 357.** Přeloženo je všech **452 textů jeho lokalizačního katalogu**. Font sdílených řádků nápovědy nastavení spravuje hlavní Azeroth česky 0.8.10 nebo novější; se starší verzí zůstávají tyto řádky v nativním fontu. Panel nákladů a zisku v okně profesí WoW: Forever používá český font i po změně receptu a překreslení cen a šedá vlajka Azeroth česky vrací anglické popisky a původní font. V seznamu addonů se modul jmenuje **Azeroth cesky: Auctionator** a má stejné logo jako hlavní Azeroth česky. Ověření opravy ve hře čeká.

## Instalace

1. Nainstaluj [Auctionator](https://www.curseforge.com/wow/addons/auctionator).
2. Stáhni instalační balíček `AAzerothAuctionator-<verze>.zip` z příloh v [Releases](https://github.com/No898/azeroth-cesky-auctionator/releases). GitHub tlačítko **Code → Download ZIP** stahuje vývojové zdroje, nikoli instalační balíček.
3. Při vypnuté hře rozbal složku `AAzerothAuctionator` do `Interface/AddOns` svého klienta WoW: Forever. Složku nepřejmenovávej.
4. Ve výběru addonů zapni **Auctionator** i **Azeroth cesky: Auctionator** a přihlas se do hry.

Výsledná struktura:

```text
Interface/AddOns/
├── Auctionator/
└── AAzerothAuctionator/
    ├── AAzerothAuctionator.toc
    ├── Translations.lua
    ├── Fonts.lua
    ├── CraftingInfo.lua
    ├── Fonts/
    │   ├── GentiumBook-Regular.ttf
    │   └── OFL.txt
    └── Textures/
        └── AddonLogo.tga
```

Čeština se použije automaticky. Hlavní addon **Azeroth česky není potřeba**. Pokud ho máš, panel nákladů a zisku v okně profese se řídí jeho vlajkou: šedá vlajka znamená anglické texty Auctionatoru. Pro návrat k jazyku herního klienta vypni pouze **Azeroth cesky: Auctionator** a znovu načti rozhraní. Ostatní překladové moduly Auctionatoru nech vypnuté; sdílejí jeden přepis jazyka.

Při aktualizaci nahraď celou složku a úplně restartuj klienta, aby se načetla nová metadata a nezůstaly staré soubory. Rozhraní Auctionatoru používá přibalený Gentium Book se zachováním velikosti písma a barev. Seznam addonů a sdílené herní fonty se nemění; název bez diakritiky je čitelný i před přihlášením.

Nepřekládaná jména v seznamu překladatelů zachovávají původní font kvůli cizojazyčným znakům. Font sdílených řádků nápovědy nastavení Auctionatoru spravuje hlavní Azeroth česky přes volitelné API. Bez tohoto API se český text těchto řádků zobrazí v nativním fontu.

## Co se překládá

- Vlastní texty Auctionatoru: nákup, prodej, rušení aukcí, seznamy, nastavení a aukční nápovědy.
- Nové texty, pro které ještě nemáme překlad, Auctionator automaticky doplní anglicky.
- Názvy předmětů, kouzel a kategorií dodané hrou i některá tlačítka používající přímo texty Blizzardu zůstávají v jazyce klienta.
- Pořadí částí data určuje Auctionator; tento modul překládá názvy měsíců a dní, ale formát data nepřepisuje.

Jde o komunitní překlad používající rozhraní doporučené autorem Auctionatoru. Balíček neobsahuje samotný Auctionator ani nemění jeho soubory, herní globální texty, ceny, vyhledávací údaje či uložená nastavení. Podpora dalších variant WoW zatím není ověřená; TOC cílí pouze na Forever (`16001`).

## Vývoj a kontrola

Potřebuješ Python 3.9 nebo novější. Při běžném hraní Python ani žádný nástroj nepotřebuješ.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/catalog.py fetch
.venv/bin/python scripts/catalog.py check
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/catalog.py package
```

`fetch` stáhne konkrétní oficiální vydání Auctionatoru a ověří SHA-256. Testy používají jeho skutečný lokalizační resolver; nepouštějí WoW. Instalační ZIP a jeho kontrolní součet vzniknou v `dist/`. Na Windows použij `.venv\Scripts\python.exe`.

Překlady se upravují v [`locales/csCZ.json`](https://github.com/No898/azeroth-cesky-auctionator/blob/main/locales/csCZ.json). Po úpravě spusť:

```sh
python3 scripts/catalog.py build
```

Vygenerovaný `addon/AAzerothAuctionator/Translations.lua` se ukládá do repozitáře, ale neupravuje ručně. Po každé změně spusť kontroly a testy. CI navíc vytvoří instalační ZIP jako artefakt; nic automaticky nepublikuje na CurseForge.

Postup aktualizace: [CONTRIBUTING.md](https://github.com/No898/azeroth-cesky-auctionator/blob/main/CONTRIBUTING.md). Kontrola ve hře: [docs/GAME_TEST.md](https://github.com/No898/azeroth-cesky-auctionator/blob/main/docs/GAME_TEST.md). Architektura: [docs/ARCHITECTURE.md](https://github.com/No898/azeroth-cesky-auctionator/blob/main/docs/ARCHITECTURE.md).

## Autoři

Auctionator: **plusmouse, Borjamacare a přispěvatelé původního projektu**. Český překlad: **Azeroth česky / No898**. Původní autorské údaje a odkazy na podporu Auctionatoru zůstávají zachované.

Přibalený nezměněný **Gentium Book 7.000 Regular**: Copyright (c) 2003–2025 SIL Global. Licence SIL Open Font License 1.1 je v `Fonts/OFL.txt`; původ a kontrolní součty jsou v [dokumentaci](https://github.com/No898/azeroth-cesky-auctionator/blob/main/docs/ARCHITECTURE.md#font).

English: standalone Czech translation for Auctionator, using its supported `AUCTIONATOR_LOCALES_OVERRIDE` callback. Requires Auctionator. Version 0.1.8 targets WoW: Forever 1.60.1 and Auctionator 357 and fixes Czech glyphs in the crafting cost panel of the Forever professions window. Shared tooltip lines take their font from Azeroth česky 0.8.10 or newer; with an older version they stay in the default font. In-game verification is pending.
