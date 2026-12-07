# Napojení na Auctionator

Rozhodnutí z 5. 10. 2026: samostatný addon s českým katalogem. Maintainer plusmouse v komunikaci s No898 potvrdil použití `AUCTIONATOR_LOCALES_OVERRIDE` před načtením Auctionatoru a doporučil název řazený abecedně před ním. Přibalení k hlavnímu Azeroth česky je možnost pro budoucnost, nikoli technická závislost.

```text
AAzerothAuctionator.toc
  → Translations.lua nastaví AUCTIONATOR_LOCALES_OVERRIDE
Auctionator.toc
  → zaregistruje své jazykové katalogy
  → Source/Locales/Main.lua zavolá naši funkci
  → chybějící položky doplní z enUS
  → převede \\n a exportuje AUCTIONATOR_L_* pro svoje UI
```

Factory při každém zavolání vrací novou tabulku. Překladový soubor zapisuje pouze zveřejněný callback. Od `alpha.3` samostatný `Fonts.lua` doplňuje font s českými znaky do vlastních oken Auctionatoru; chybějící glyfy v klientském fontu samotný katalog nevyřeší. Modul nemá uložené proměnné, síť ani závislost na hlavním Azeroth česky. Jeho API volitelně používá pro sdílené řádky nápovědy a vlajku okna profese. Bez Auctionatoru fontová část neprovádí žádné změny.

## Font

Distribuujeme původní nezměněný `GentiumBook-Regular.ttf` z Gentium Book 7.000, Copyright (c) 2003–2025 SIL Global, pod SIL Open Font License 1.1. Celá licence je součástí ZIPu v `Fonts/OFL.txt`. Zdroj: [oficiální archiv SIL](https://software.sil.org/downloads/r/gentium/GentiumBook-7.000.zip). Stejný soubor používá hlavní Azeroth česky, ale tento modul obsahuje vlastní kopii a funguje samostatně.

| Soubor | SHA-256 |
| --- | --- |
| GentiumBook-Regular.ttf | `2027f6a864e5a9907c113438969d1d03fa91dfdd1a3885fa0fdeb496f0f682e4` |
| OFL.txt | `dcae5818b104b6cb24334bb4c92f7896d1ac988529ca4654ff21361a7b5b94ee` |

Fontová část hledá pouze pojmenované rámce `Auctionator*` a jejich potomky, včetně vlastních anonymních obalů záložek. Nemění sdílené objekty `GameFont*`, rodičovský AuctionFrame ani herní globální texty. Zachovává velikost, styl a barvu; tlačítka dostávají soukromé kopie fontů pro normální, zvýrazněný i vypnutý stav. Nepřekládaný region `TranslatorsText` zachovává původní font, protože Gentium neobsahuje čínské znaky v autorských jménech. Skenovací tooltipy, protected a forbidden rámce vynechává. Za boje se změny odkládají do `PLAYER_REGEN_ENABLED`.

Samostatný hook `GameTooltip:Show()` obsluhuje pouze sledovaný prvek Auctionatoru s explicitním textem nápovědy. Sdílené řádky `TextLeftN` a `TextRightN` patřící přímo k `GameTooltip`, `ShoppingTooltip1`, `ShoppingTooltip2` nebo `ItemRefTooltip` smí měnit jen hlavní Azeroth česky. Companion u nápovědy nastavení předává řádek a jeho text volitelné metodě `ApplyTooltipFont` z `AzerothCeskyAPI.GetInterface(1)`. Když se font změní, hook jednou přepočítá zalomení. Při `SetOwner` nebo `OnHide` požádá o obnovu přes `RestoreTooltipFont`, pokud ji API nabízí. Podobu fontu a obnovu při vyčištění či skrytí tooltipu včetně odkladu za boje řeší hlavní addon. Bez `ApplyTooltipFont` používají tyto řádky nativní font.

Ostatní textové regiony nápovědy nastavení dostávají přibalený font. Při změně vlastníka nebo skrytí se jim vrací uložený font, pokud ho mezitím nikdo nezměnil. Nápovědy předmětů a jiných addonů změnu neaktivují. Nové změny se za boje neprovádějí.

Po načtení Auctionatoru a otevření aukce proběhne jednorázové vyhledání jeho oken. `OnShow`, vlastní továrny nastavení/dialogů a události výsledkových tabulek zachytí dodatečně vytvořené texty i řádky při posouvání. Sleduje se jak `ScrollArea.ScrollBox` tabulek, tak přímý `ScrollBox` nákupních seznamů a nedávných hledání. Obnovy se slučují do následujícího snímku; neběží žádná periodická kontrola ani globální hook vytváření rámců. Callbacky posouvání používají samostatného vlastníka, aby nenahradily registrace Auctionatoru. Post-hooky nemění návratové hodnoty ani aukční funkce. Při vypnutí modulu a novém načtení rozhraní se původní fonty obnoví vytvořením původního UI.

Lua testy kontrolují rozsah zásahů, stavy tlačítek, pozdní vytvoření a posouvání řádků, odložení za boje a opakované otevření. Se skutečným tooltip mixinem z ověřeného archivu Auctionatoru kontrolují také dočasné změny nápověd a jejich obnovu. Kontrola skutečné cmap tabulky fontu ověřuje české glyfy. Herní rasterizaci a spolupráci s ostatními addony musejí ověřit herní testy.

### Panel výroby v okně profese

Auctionator 357 zakládá při `TRADE_SKILL_SHOW` panel `AuctionatorCraftingInfo` v `TradeSkillFrame` a při `CRAFT_SHOW` panel `AuctionatorEnchantInfoFrame` v `CraftFrame`. Každý má jeden `Total` typu FontString z XML šablony s `GameFontNormal` a text tlačítka `SearchButton` ze šablony Blizzardu. `UpdateTotal` přepisuje obsah stejného `Total` při změně receptu a cen. U výroby obsahuje náklady i zisk včetně případné poznámky, u očarování náklady. V archivu 357 skládá popisek nejlevnější kvality pouze větev Mainline. Obě dohledaná místa i tento popisek používají jako součást víceřádkového textu.

Od 0.1.6 nastavuje `CraftingInfo.lua` font hned po `Initialize` a po každém `UpdateTotal`. Prochází pouze regiony daného panelu a jeho vlastní potomky, takže zachytí i FontString přidaný nebo znovu nastylovaný při překreslení. Font nastavuje přímo na regionu. Tlačítka dostávají soukromé kopie stavových fontů. Obecné vyhledávání fontů tyto panely vynechává, aby při šedé vlajce znovu nenasadilo Gentium.

WoW: Forever (`Auctionator.Constants.IsForever`) ale načítá větev Mainline. Ta při `TRADE_SKILL_SHOW` volá `Auctionator.CraftingInfo.InitializeProfessionsFrame` a zakládá `AuctionatorCraftingInfoProfessionsFrame` v `ProfessionsFrame.CraftingPage.SchematicForm`. `TradeSkillFrame` a `AuctionatorCraftingInfo` tam neexistují; ve hře 1.60.1 vrací `/run print(AuctionatorCraftingInfo)` hodnotu `nil`. Od 0.1.8 proto `CraftingInfo.lua` zavěšuje i `InitializeProfessionsFrame` a obsluhuje stejně tento panel. Jeho `GetInfoText(schematicForm, showProfit)` dostává rodičovský formulář a příznak zisku. Text obsahuje i `Náklady s nejlevnější kvalitou:`. Panel objednávek `AuctionatorCraftingInfoProfessionsOrderFrame` Forever nezakládá; seznam ho obsahuje jen pro úplnost.

Pokud `AzerothCeskyAPI.GetInterface(1).IsWindowOriginal` vrátí `true`, panel obnoví uložené fonty a použije anglické texty. Pro jedno synchronní volání `GetInfoText` použije příslušné hodnoty z `AUCTIONATOR_LOCALES.enUS()` a hned vrátí české. Tlačítko hledání dostane `SEARCH` z enUS. Odběr `Subscribe` reaguje na `windows`, `preferences` a `ready`. Skrytý panel převezme změnu při otevření, práce odložená kvůli boji při `PLAYER_REGEN_ENABLED` nebo při pozdějším otevření. Bez kompatibilního API se použije čeština. Cizí `AUCTIONATOR_LOCALES_OVERRIDE` vypíná zásahy companionu.

### Vlastní položka v seznamu addonů

Od `alpha.5` je název v TOC na přání autora `Azeroth cesky: Auctionator`, bez diakritiky. Seznam addonů tak používá stejný původní font jako ostatní položky a název je čitelný i před přihlášením. Dřívější `AddonList.lua` z alpha.4 byl odstraněn; modul do seznamu addonů nezasahuje. Český font zůstává omezený na vlastní okna a nápovědy nastavení Auctionatoru.

Logo v `Textures/AddonLogo.tga` je nezměněná kopie loga hlavního Azeroth česky z místní instalace, převzatá na výslovné přání autora. SHA-256: `3560d56d094cdb2948bdeb3f53aecd140193c34283c28195e8bb43f72dd8d929`. TOC odkazuje na vlastní kopii přes `IconTexture`; hlavní addon není potřeba.

Složka se nesmí přejmenovat: `AAzerothAuctionator` se řadí před `Auctionator`. Manifest se jmenuje stejně jako složka. `Title` obsahuje samostatný název zobrazený hráči. TOC nemá závislost na Auctionatoru a není LoadOnDemand. Skutečný loader hry je potřeba ověřit ve hře; Lua testy ho nesimulují jako důkaz kompatibility.

Jeden globální callback znamená jeden aktivní překladový modul. Při více modulech záleží na pořadí zápisů a poslední může předchozí překlad nahradit. Proto se podporuje zapnutý pouze tento modul. Vlastní nastavení jazyka není potřeba; zapnutí addonu zvolí češtinu, vypnutí a načtení rozhraní obnoví jazyk klienta.

## Referenční upstream

- [Auctionator 357](https://www.curseforge.com/wow/addons/auctionator/files/9879114), oficiální archiv a SHA-256 v `locales/upstream.json`.
- `Locales/enUS.lua`: 452 unikátních klíčů; opakované přiřazení např. `PRICE` přebírá poslední hodnotu, stejně jako Lua.
- `Source/Locales/Main.lua`: callback, anglický fallback při `nil`, newline normalizace, export globálů a `Auctionator.Locales.Apply`.
- `Source/Utilities/PrettyDate.lua`: pevné pořadí měsíc–den pro nekorejské klienty; samotné překlady jej nemění.
- [Existující turecký modul](https://github.com/Auctionator/AAuctionatorTurkish) používá stejné rozhraní.

Starší návrh vestavěného přepínače jazyků není součástí této implementace. Zdrojové soubory a knihovny Auctionatoru se nepřibalují. Testy používají ověřený archiv lokálně v ignorované `.cache/`.
