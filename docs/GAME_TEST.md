# Ověření ve WoW: Forever

Stav: **první test alpha.2 odhalil chyby; úplné ověření oprav v 0.1.0 čeká**. Vydání 0.1.0 přebírá překlad i běhový kód alpha.6. Snímky od No898 z 5. 10. 2026 po místní instalaci do Forever 1.60.1 s Auctionatorem 340 potvrzují načtené české texty, ale také chybějící glyfy ř/ě/ň/č v popiscích a datech, překryv Nový seznam / Importovat a zkrácené dlouhé názvy filtrů a sloupců. Přesná zapnutá sada addonů a měřítko UI nejsou potvrzené.

Alpha.3 přidala vlastní font s českými glyfy a zkrátila problematické popisky. Izolované Lua testy neověřují herní rasterizaci ani rozložení. Při ověření 0.1.0 vyplň výsledek, datum, build klienta a verze obou addonů; označení Release samo o sobě neznamená splnění tohoto checklistu.

## Opakování nahlášených chyb v alpha.3

- [ ] Po úplném restartu otevři nastavení a rozšířené hledání: ř, ě, ň, č se zobrazují správně.
- [ ] Nový seznam, Import a Export se nepřekrývají; zkontroluj i najetí myší a vypnutá tlačítka.
- [ ] Cena odkupu, Úr. použití, Úroveň předm. a Úr. předm. se vejdou do filtrů a sloupců.
- [ ] V historii cen mají neděle / říjen / čtvrtek správné znaky i po posunu tabulky a novém hledání.
- [ ] Font funguje i při zapnutém samotném Auctionatoru a českém modulu, bez hlavního Azeroth česky.
- [ ] Nativní záložky a jiná okna hry mají původní fonty; po vypnutí modulu a `/reload` se vrátí i fonty Auctionatoru.

## Název a logo v alpha.5

No898 po nahlášení rozbitého `č` v názvu zvolil název bez diakritiky a původní font seznamu. Alpha.5 proto odstraňuje fontový zásah do seznamu z alpha.4 a zachovává původní logo hlavního addonu.

- [ ] Po úplném restartu má položka název „Azeroth cesky: Auctionator“, logo hlavního Azeroth česky a stejný font jako ostatní položky — u výběru postavy i přes Esc → AddOns ve hře.
- [ ] Posuň seznam mimo naši položku a zpět; název zůstává správný a fonty jiných addonů se nemění.
- [ ] Zopakuj kontrolu bez hlavního Azeroth česky, pouze s Auctionatorem a českým modulem.
- [ ] Změna stavu zapnutí a vyhledávání v seznamu fungují jako předtím; žádné nové Lua chyby.

Název bez diakritiky nevyžaduje zásah do fontu seznamu.

## Opravy z review v alpha.6

- [ ] V Informacích jsou čínské znaky ve jménech překladatelů čitelné a nadpis Překladatelé má českou diakritiku.
- [ ] Při otevřeném okně vytvoř a rozbal nákupní seznam s českými znaky; ověř nové řádky i po posouvání a přidání nedávného hledání.
- [ ] S hlavním Azeroth česky 0.8.10 nebo novějším, který nabízí `ApplyTooltipFont`, najeď opakovaně na nastavení automatického hledání seznamu. Zkontroluj české znaky, zalomení a stálou velikost písma.
- [ ] Zopakuj najetí bez hlavního addonu nebo s jeho starší verzí (0.8.9 a dřívější) bez `ApplyTooltipFont`. Sdílené řádky zobrazují český text v nativním fontu.
- [ ] Po nápovědě nastavení otevři nápovědu předmětu a jiného addonu: mají původní font. Ověř také skrytí nápovědy při přechodu do boje a absenci Lua/taint chyb.

## Instalace a načtení

- [ ] Nainstaluj instalační ZIP do klienta Forever 1.60.1, vedle Auctionatoru 357.
- [ ] Ponech původní složku `AAzerothAuctionator`, vypni ostatní jazykové moduly Auctionatoru.
- [ ] Nejprve spusť pouze Auctionator a český modul, bez hlavního Azeroth česky. Proveď úplný restart klienta.
- [ ] V seznamu addonů je „Azeroth cesky: Auctionator“, bez chybné verze nebo chybějící závislosti.
- [ ] Po přihlášení jsou záložky Nákup, Prodej a Rušení aukcí česky už při prvním otevření.
- [ ] `/reload` češtinu zachová. Vypnutí českého modulu a nové načtení obnoví jazyk klienta.
- [ ] Překlad nic nemění v uložených cenách, seznamech, profilech ani aukcích.

## Panel výroby v okně profesí v 0.1.8

Forever má jen novější okno profesí. Panel se jmenuje `AuctionatorCraftingInfoProfessionsFrame`; `AuctionatorCraftingInfo` a `AuctionatorEnchantInfoFrame` v něm nevznikají. Kroky níže proto kontroluj s tímto panelem, včetně očarování.

1. Na anglickém klientu WoW: Forever 1.60.1 ověř v seznamu addonů Auctionator **357** a companion **0.1.8**. Nejprve zapni i hlavní Azeroth česky kvůli vlajce. Po výměně ZIPu klient úplně restartuj.
2. V nastavení Auctionatoru zapni panel výroby, náklady i zisk. Vyhledej `Thorium Ore` a `Thorium Bar` v aukci, aby Auctionator měl uložené ceny materiálu i výsledku.
3. Otevři **Mining → Smelting** a vyber **Smelt Thorium**. S českou vlajkou zkontroluj pod materiály `K výrobě:` a `Zisk:`, čísla, ikony mincí a případnou poznámku. Pokud je vidět i `Náklady s nejlevnější kvalitou:`, zkontroluj ji stejně a ulož snímek. V připnutých zdrojích 357 se tento popisek skládá jen ve větvi Mainline.
4. Vyber jiný recept s materiály a vrať se na **Smelt Thorium**. Zopakuj vyhledání cen s otevřeným oknem, pokud to rozložení dovolí. Zkontroluj diakritiku, zalomení a tlačítko **Hledat** včetně najetí myší a nového otevření okna.
5. V otevřeném okně přepni vlajku na šedou. Zkontroluj `To Craft:`, `Profit:`, tlačítko **Search** a původní font. Cestu fontu můžeš na klientu porovnat pomocí `/dump AuctionatorCraftingInfoProfessionsFrame.Total:GetFont()` před přepnutím a po něm. Změň recept s šedou vlajkou a pak přepni zpět. V češtině výpis opět ukáže `GentiumBook-Regular.ttf`.
6. Otevři **Enchanting**, vyber očarování s materiálem s uloženou cenou a přepni na jiné. Zopakuj kontrolu `K výrobě:`, vlajky a tlačítka hledání. Pro panel v `CraftFrame` použij stejnou kontrolu fontu s `/dump AuctionatorEnchantInfoFrame.Total:GetFont()`.
7. Zopakuj otevření a změnu receptů pouze s Auctionatorem a companionem. Zaznamenej diakritiku a případné Lua chyby či blokované akce při opětovném otevření po boji. Připiš přesný build klienta, verze addonů a výsledek pro každé okno.

## Texty a funkce

- [ ] Nákupní seznam: vytvoření, přejmenování, hledání, rozšířené filtry, import a export.
- [ ] Dlouhé texty a diakritika v nastavení a nápovědách: č, ř, ě, š, ž, ů, ď, ť, ň, ú.
- [ ] Tlačítka a sloupce se vejdou při běžném i zmenšeném měřítku UI; texty se nepřekrývají.
- [ ] Nákupní dialog správně rozlišuje celkovou cenu, cenu za kus a množství.
- [ ] Prodejní dialog správně zobrazuje zálohu, příhoz, cenu za kus, velikost balíku a délku aukce.
- [ ] Kontrola podbízení a potvrzení zrušení aukce mají srozumitelný text.
- [ ] Úplný sken správně zobrazuje průběh, počet předmětů a prodlevu dalšího skenu.
- [ ] Nápovědy, historie cen, zalomení řádků a barvy zůstávají funkční.
- [ ] Bez nových Lua chyb; porovnej s kontrolním spuštěním pouze s Auctionatorem.
- [ ] Zopakuj základní kontrolu s hlavním Azeroth česky a běžnou sadou addonů.

Nákupy, vystavení ani rušení skutečných aukcí nejsou součástí automatických testů. Pokud je ověřuješ ručně, zvol své testovací předměty. Popisky převzaté z Blizzard UI a herní názvy nejsou součástí tohoto katalogu; při hlášení uveď konkrétní obrazovku.
