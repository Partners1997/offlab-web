# OFF. Lab — právne dokumenty e-shopu (obchodné podmienky, reklamačný poriadok,
# odstúpenie od zmluvy). Texty upravuj tu, potom spusti python3 build.py.
# Stav právnej úpravy: december 2026 (zákon č. 108/2024 Z. z. v znení 310/2025 a 311/2025,
# Občiansky zákonník, Obchodný zákonník). Pred spustením predaja skontroluje advokát.

from data import SITE, SHOP

EFFECTIVE = "3. 12. 2026"
EMAIL = SITE["email"]
WEB = "www.offlab.sk"

# Odhad nákladov na vrátenie tovaru, ktorý nemožno vrátiť poštou (§ 5 zák. 108/2024).
# Zahŕňa odpojenie, vypustenie, naloženie a odvoz po Slovensku. [OVERIŤ s predávajúcim]
RETURN_COST = {
    "tub": 290,        # vane frostbox.
    "big": 150,        # Chiller Ultra, panely RL PRO 1000/1200/2000, stojan MS 300 PRO
    "mat": 90,         # podložka drops.
}


def _eur(cents):
    s = f"{cents / 100:,.2f}".replace(",", " ").replace(".", ",")
    return (s[:-3] if s.endswith(",00") else s) + " €"


def seller_block():
    return (f'<b>{SITE["company"]}</b>, so sídlom {SITE["address"]}, {SITE["ids"]}, '
            f'{SITE["register"][0].lower() + SITE["register"][1:]} (ďalej „predávajúci“).')


def install_list():
    p = SHOP["products"]
    names = [v["name"] for v in p.values() if v["delivery"] == "install"]
    return ", ".join(names)


def terms_html():
    s = SHOP["shipping"]
    pick = SHOP["pickup_address"] or "adresa uvedená v potvrdení objednávky"
    return f'''
  <p class="muted">Platné a účinné od {EFFECTIVE}. Vzťahujú sa na objednávky odoslané od tohto dňa.</p>

  <h2>Článok 1. Úvodné ustanovenia</h2>
  <ol>
    <li>Tieto všeobecné obchodné podmienky (ďalej „podmienky“) upravujú práva a povinnosti pri kúpe tovaru cez internetový obchod OFF. Lab na adrese {WEB} (ďalej „e-shop“).</li>
    <li>Predávajúci: {seller_block()} Kontakt: telefón {SITE["phone"]}, e-mail {EMAIL}. Adresa pre doručovanie písomností a vrátenie tovaru: {SITE["address"]}.</li>
    <li>Orgán dozoru: Slovenská obchodná inšpekcia (SOI), Inšpektorát SOI pre Banskobystrický kraj, Dolná 46, 974 00 Banská Bystrica.</li>
    <li>Kupujúcim je spotrebiteľ alebo podnikateľ. <b>Spotrebiteľ</b> je fyzická osoba, ktorá pri uzatváraní a plnení zmluvy nekoná v rámci svojej podnikateľskej činnosti ani povolania. <b>Podnikateľ</b> je kupujúci, ktorý nakupuje v rámci svojej podnikateľskej činnosti, najmä ak pri objednávke uvedie obchodné meno, IČO alebo IČ DPH. Ustanovenia určené len spotrebiteľom sa na podnikateľa nevzťahujú. Osobitné pravidlá pre podnikateľov sú v článku 12.</li>
    <li>Vzťahy so spotrebiteľom sa riadia najmä Občianskym zákonníkom a zákonom č. 108/2024 Z. z. o ochrane spotrebiteľa. Vzťahy s podnikateľom sa riadia Obchodným zákonníkom. Nič v týchto podmienkach neobmedzuje práva, ktoré spotrebiteľovi priznáva zákon a ktorých sa nemožno vzdať.</li>
    <li>Odoslaním objednávky kupujúci potvrdzuje, že sa s podmienkami oboznámil a súhlasí s nimi. Na objednávku sa použije znenie podmienok platné v čase jej odoslania.</li>
  </ol>

  <h2>Článok 2. Tovar a informácie o ňom</h2>
  <ol>
    <li>Tovar je opísaný na stránke produktu: hlavné vlastnosti, rozmery, cena a spôsob doručenia. Obrázky a kresby sú ilustračné. Farebné odtiene sa môžu na rôznych obrazovkách mierne líšiť.</li>
    <li>Ponuka tovaru a cien platí, kým je tovar na stránke zobrazený, alebo do vypredania zásob. Ak tovar nie je skladom, predávajúci kupujúceho bez zbytočného odkladu informuje o termíne dodania.</li>
    <li>Tovar nie je zdravotníckou pomôckou a nie je určený na diagnostiku, liečbu ani prevenciu ochorení. Pred použitím si kupujúci prečíta návod a bezpečnostné upozornenia výrobcu. Pri ochoreniach srdca a ciev, vysokom krvnom tlaku, epilepsii, citlivosti na svetlo, užívaní liekov, ktoré ju zvyšujú, v tehotenstve alebo pri inom zdravotnom obmedzení sa kupujúci pred použitím poradí s lekárom.</li>
    <li>Vane frostbox. s logom na mieru sa vyrábajú podľa podkladov kupujúceho. Kupujúci zodpovedá za to, že má k logu potrebné práva a že jeho použitie neporušuje práva tretích osôb.</li>
  </ol>

  <h2>Článok 3. Objednávka a uzavretie zmluvy</h2>
  <ol>
    <li>Kupujúci vloží tovar do košíka, v pokladni vyplní údaje, zvolí spôsob doručenia a platby a odošle objednávku tlačidlom „Objednať s povinnosťou platby“. Pred odoslaním vidí zhrnutie objednávky vrátane celkovej ceny, dopravy a DPH a môže údaje opraviť.</li>
    <li>Odoslanie objednávky je návrh na uzavretie kúpnej zmluvy. Prijatie objednávky a platby potvrdí predávajúci e-mailom (potvrdenie objednávky, potvrdenie o platbe alebo faktúra). <b>Kúpna zmluva vzniká doručením potvrdenia objednávky kupujúcemu</b>, najneskôr však odovzdaním tovaru.</li>
    <li>Predávajúci môže objednávku odmietnuť alebo od zmluvy odstúpiť, najmä ak (a) tovar sa prestal vyrábať, nie je dostupný u dodávateľa alebo sa podstatne zmenila jeho nákupná cena, (b) cena alebo iný údaj bol na webe uvedený zjavne chybne, napríklad v dôsledku technickej chyby alebo preklepu, (c) kupujúci uviedol nepravdivé alebo neúplné údaje, alebo (d) miesto doručenia nespĺňa podmienky inštalácie podľa článku 6. O odmietnutí predávajúci kupujúceho bez zbytočného odkladu informuje a všetko, čo zaplatil, mu vráti do 14 dní rovnakým spôsobom, akým platil.</li>
    <li>Kupujúci je povinný uviesť pravdivé a úplné údaje. Predávajúci môže kupujúceho kontaktovať telefonicky alebo e-mailom kvôli overeniu objednávky a dohode o termíne doručenia.</li>
    <li>Zmluva sa uzatvára v slovenskom jazyku. Predávajúci zmluvu (objednávku, potvrdenie a faktúru) archivuje v elektronickej podobe. Kupujúcemu je prístupná v e-mailoch, ktoré mu predávajúci poslal. Tieto podmienky si kupujúci môže kedykoľvek uložiť alebo vytlačiť.</li>
  </ol>

  <h2>Článok 4. Cena</h2>
  <ol>
    <li>Ceny sú uvedené v eurách vrátane DPH. Predávajúci je platiteľom DPH.</li>
    <li>Celková cena objednávky zahŕňa cenu tovaru a cenu zvoleného doručenia. Pri tovare s doručením „Dovoz a inštalácia“ ({install_list()}) sú dovoz po Slovensku a inštalácia v cene tovaru za podmienok článku 6.</li>
    <li>Rozhodujúca je cena v čase odoslania objednávky. Pri zjavne chybnej cene sa postupuje podľa článku 3 ods. 3 písm. b).</li>
  </ol>

  <h2>Článok 5. Platba</h2>
  <ol>
    <li>Kupujúci môže zaplatiť (a) platobnou kartou, cez Apple Pay alebo Google Pay, alebo (b) bankovým prevodom. Platby spracúva poskytovateľ platobných služieb Stripe Payments Europe, Limited (Írsko). Údaje o platobnej karte predávajúci nevidí ani neukladá.</li>
    <li>Pri platbe prevodom dostane kupujúci od Stripe platobné údaje (číslo účtu a referenciu). Kúpnu cenu je potrebné uhradiť do 7 dní od odoslania objednávky so správnou referenciou. Ak platba v tejto lehote nepríde, objednávka sa ruší a zmluva nevznikne alebo zaniká. Prípadnú neskôr prijatú platbu predávajúci vráti.</li>
    <li>Kúpna cena je zaplatená pripísaním celej sumy na účet predávajúceho alebo poskytovateľa platobných služieb. Tovar sa expeduje alebo inštaluje až po zaplatení celej kúpnej ceny, ak sa strany nedohodnú inak.</li>
    <li>Faktúru (daňový doklad) dostane kupujúci e-mailom. Ak kupujúci uvedie údaje firmy, faktúra sa vystaví na firmu.</li>
    <li><b>Výhrada vlastníctva:</b> Vlastnícke právo k tovaru prechádza na kupujúceho až úplným zaplatením kúpnej ceny.</li>
  </ol>

  <h2>Článok 6. Doručenie a inštalácia</h2>
  <ol>
    <li>Predávajúci doručuje len na území Slovenskej republiky. Spôsoby doručenia a ceny:
      <ul>
        <li>{s["install"]["name"]}: v cene tovaru. Platí pre: {install_list()}. Ak košík obsahuje takýto tovar, ostatný tovar z objednávky predávajúci privezie spolu s ním.</li>
        <li>{s["packeta-point"]["name"]}: {_eur(s["packeta-point"]["price"])}.</li>
        <li>{s["packeta-home"]["name"]}: {_eur(s["packeta-home"]["price"])}.</li>
        <li>{s["pickup"]["name"]}, {pick}: zadarmo, v čase dohodnutom e-mailom alebo telefonicky.</li>
      </ul>
    </li>
    <li><b>Lehota dodania.</b> Tovar skladom predávajúci odošle zvyčajne do 2 pracovných dní od zaplatenia. Termín dovozu a inštalácie dohodne predávajúci s kupujúcim telefonicky, zvyčajne do 14 dní od zaplatenia. Ak tovar nie je skladom, predávajúci oznámi predpokladaný termín. Predávajúci dodá tovar najneskôr do 30 dní od uzavretia zmluvy, ak sa strany nedohodnú inak. Ak predávajúci tovar v tejto alebo dodatočne dohodnutej primeranej lehote nedodá, spotrebiteľ môže od zmluvy odstúpiť.</li>
    <li><b>Podmienky inštalácie.</b> Kupujúci pred termínom inštalácie zabezpečí, aby
      <ul>
        <li>bol k miestu inštalácie voľný prístup pre tovar a dve osoby: dvere, chodby a schodiská dostatočne široké pre rozmery tovaru uvedené na webe, bez nutnosti demontáže stavebných prvkov,</li>
        <li>podklad bol rovný, pevný a s nosnosťou zodpovedajúcou hmotnosti naplnenej vane vrátane osôb, pri balkónoch, terasách a vyšších podlažiach na základe posúdenia statika na náklady kupujúceho,</li>
        <li>v dosahu prívodného kábla bola elektrická zásuvka 230 V istená prúdovým chráničom podľa platných noriem, s revíziou, a v dosahu bol zdroj vody na naplnenie a možnosť vypustenia vody,</li>
        <li>pri vonkajšej inštalácii bol tovar chránený podľa návodu výrobcu.</li>
      </ul>
      Elektroinštaláciu, stavebné úpravy a posúdenie statiky predávajúci nevykonáva a za ne nezodpovedá.</li>
    <li>Ak na mieste nie sú splnené podmienky podľa odseku 3, alebo kupujúci v dohodnutom termíne nie je prítomný a termín nezrušil najneskôr 24 hodín vopred, predávajúci môže inštaláciu odmietnuť a kupujúci uhradí preukázateľné náklady zbytočnej cesty (doprava a čas technikov). Predávajúci navrhne náhradný termín. Ak kupujúci ani v náhradnom termíne neumožní dodanie, predávajúci môže od zmluvy odstúpiť. Kúpnu cenu vráti po odpočítaní preukázateľných nákladov, ktoré mu vznikli.</li>
    <li>Pri doručení cez Packetu kupujúci skontroluje neporušenosť zásielky. Poškodenú zásielku odporúčame neprevziať, alebo s dopravcom spísať záznam o poškodení a predávajúceho bez zbytočného odkladu informovať. Práva spotrebiteľa zo zodpovednosti za vady tým nie sú dotknuté.</li>
    <li>Ak si kupujúci zásielku Packeta nevyzdvihne v úložnej lehote alebo odmietne prevziať tovar bez zákonného dôvodu, predávajúci môže od zmluvy odstúpiť. Kúpnu cenu vráti po odpočítaní preukázateľných nákladov na doručenie a vrátenie zásielky.</li>
    <li>Nebezpečenstvo škody na tovare prechádza na spotrebiteľa okamihom, keď tovar prevezme on alebo ním určená osoba (nie dopravca).</li>
  </ol>

  <h2>Článok 7. Odstúpenie od zmluvy spotrebiteľom</h2>
  <ol>
    <li><b>Spotrebiteľ môže odstúpiť od zmluvy bez udania dôvodu do 14 dní</b> odo dňa, keď on alebo ním určená osoba (nie dopravca) prevezme tovar. Ak sa tovar dodáva po častiach, lehota plynie od prevzatia poslednej časti.</li>
    <li><b>Ako odstúpiť.</b> Najjednoduchšie cez online funkciu „<a href="odstupenie-od-zmluvy.html">Odstúpiť od zmluvy tu</a>“ na webe. Po odoslaní hneď dostaneš e-mailom potvrdenie s dátumom a časom odstúpenia. Odstúpiť môžeš aj iným jednoznačným vyhlásením: e-mailom na {EMAIL}, listom na adresu predávajúceho alebo cez vzorový formulár na stránke <a href="odstupenie-od-zmluvy.html">Odstúpenie od zmluvy</a>. Lehota je zachovaná, ak vyhlásenie odošleš posledný deň lehoty.</li>
    <li><b>Vrátenie tovaru.</b> Tovar vráť predávajúcemu najneskôr do 14 dní odo dňa odstúpenia. Tovar doručovaný cez Packetu pošli na adresu predávajúceho alebo ho prines do OFF. Studio na adrese {pick}. Pri tovare, ktorý pre jeho povahu nemožno vrátiť poštou ({install_list()}), predávajúci dohodne termín vyzdvihnutia. Kupujúci tovar pred vyzdvihnutím odpojí, vyprázdni a vysuší podľa návodu, ak sa nedohodne inak.</li>
    <li><b>Náklady na vrátenie znáša spotrebiteľ.</b> Pri tovare, ktorý nemožno vrátiť poštou, predávajúci odhaduje náklady na vyzdvihnutie a odvoz takto: vane frostbox. {RETURN_COST["tub"]} €, Chiller Ultra, panely RL PRO 1000, 1200, 2000 a stojan MS 300 PRO {RETURN_COST["big"]} €, podložka drops. {RETURN_COST["mat"]} € (vrátane DPH, na jedno miesto na Slovensku). Pri tovare vrátenom poštou platí spotrebiteľ poštovné podľa zvoleného prepravcu.</li>
    <li><b>Vrátenie platieb.</b> Predávajúci vráti všetky platby prijaté od spotrebiteľa vrátane nákladov na doručenie najneskôr do 14 dní odo dňa doručenia odstúpenia, a to rovnakým spôsobom, akým spotrebiteľ platil, ak sa nedohodnú inak. Spotrebiteľovi tým nevzniknú ďalšie poplatky. Ak si spotrebiteľ zvolil iný než najlacnejší ponúkaný spôsob doručenia, predávajúci vráti náklady na doručenie len vo výške najlacnejšieho ponúkaného spôsobu. Predávajúci nie je povinný vrátiť platby skôr, ako dostane tovar späť alebo ako spotrebiteľ preukáže, že tovar odoslal, okrem prípadu, keď predávajúci navrhol, že si tovar vyzdvihne sám.</li>
    <li><b>Zníženie hodnoty tovaru.</b> Spotrebiteľ si môže tovar prezrieť a vyskúšať v rozsahu, ako by to mohol urobiť v kamennej predajni. Za zníženie hodnoty tovaru, ktoré vzniklo zaobchádzaním nad tento rámec (napríklad dlhodobé používanie vane, mechanické poškodenie, znečistenie, chýbajúce príslušenstvo), zodpovedá spotrebiteľ. Predávajúci môže uplatniť náhradu tohto zníženia hodnoty, prípadne ju po dohode započítať s vrátenou sumou.</li>
    <li><b>Kedy nemožno odstúpiť.</b> Spotrebiteľ nemôže odstúpiť od zmluvy, ktorej predmetom je
      <ul>
        <li>tovar zhotovený podľa osobitných požiadaviek spotrebiteľa alebo tovar určený osobitne pre jedného spotrebiteľa, najmä vaňa frostbox. s logom na mieru alebo inou úpravou na želanie,</li>
        <li>tovar uzavretý v ochrannom obale, ktorý nie je vhodné vrátiť z dôvodu ochrany zdravia alebo z hygienických dôvodov a ktorého ochranný obal bol po dodaní porušený, najmä maska ruby. glow a kompresné nohavice tempo., ktoré prichádzajú do priameho kontaktu s pokožkou.</li>
      </ul>
    </li>
    <li>Právo na odstúpenie podľa tohto článku nemá podnikateľ.</li>
  </ol>

  <h2>Článok 8. Zodpovednosť za vady a reklamácie</h2>
  <ol>
    <li>Predávajúci zodpovedá spotrebiteľovi za vady, ktoré má tovar pri dodaní a ktoré sa prejavia do 24 mesiacov od dodania. Po prvom odstránení vady opravou sa táto doba predlžuje o 12 mesiacov. Podrobnosti, postup a lehoty upravuje <a href="reklamacny-poriadok.html">reklamačný poriadok</a>, ktorý je súčasťou týchto podmienok.</li>
    <li>Predávajúci nezodpovedá za vady, ktoré vznikli bežným opotrebením, nesprávnou inštaláciou, ktorú nevykonal predávajúci, zásahom tretej osoby, používaním v rozpore s návodom (najmä prevádzka chladiča bez vody, bez filtra alebo pri zamrznutí, nedostatočná údržba a dezinfekcia vody), vonkajšími vplyvmi (prepätie, živelná udalosť) alebo mechanickým poškodením po prevzatí.</li>
  </ol>

  <h2>Článok 9. Bezpečnosť a používanie</h2>
  <ol>
    <li>Kupujúci používa tovar v súlade s návodom výrobcu a bezpečnostnými upozorneniami. Vaňu a chladič zapája len do elektrickej siete podľa článku 6 ods. 3. Deti a osoby so zníženou schopnosťou posúdiť riziká môžu tovar používať len pod dozorom.</li>
    <li>Predávajúci nezodpovedá za ujmu, ktorá vznikla používaním tovaru v rozpore s návodom, bezpečnostnými upozorneniami alebo týmito podmienkami. Zákonné nároky spotrebiteľa na náhradu škody tým nie sú obmedzené.</li>
  </ol>

  <h2>Článok 10. Osobné údaje</h2>
  <ol>
    <li>Osobné údaje kupujúceho predávajúci spracúva na vybavenie objednávky, doručenie, fakturáciu a vybavenie reklamácií. Podrobnosti sú na stránke <a href="ochrana-sukromia.html">Ochrana súkromia</a>.</li>
  </ol>

  <h2>Článok 11. Riešenie sporov</h2>
  <ol>
    <li>Sťažnosti a podnety vybavuje predávajúci na {EMAIL} alebo na telefóne {SITE["phone"]}.</li>
    <li>Ak spotrebiteľ nie je spokojný s tým, ako predávajúci vybavil jeho reklamáciu, alebo sa domnieva, že predávajúci porušil jeho práva, môže ho požiadať o nápravu. Ak predávajúci žiadosť zamietne alebo na ňu neodpovie do 30 dní od jej odoslania, spotrebiteľ môže podať návrh na začatie alternatívneho riešenia sporu subjektu alternatívneho riešenia sporov podľa zákona č. 391/2015 Z. z. Príslušným subjektom je Slovenská obchodná inšpekcia (www.soi.sk) alebo iná oprávnená právnická osoba zo zoznamu Ministerstva hospodárstva SR. Spotrebiteľ si môže vybrať, na ktorý subjekt sa obráti. Tým nie je dotknuté jeho právo obrátiť sa na súd.</li>
    <li>Podnet na porušenie práv spotrebiteľa môže spotrebiteľ podať aj orgánu dozoru uvedenému v článku 1.</li>
  </ol>

  <h2>Článok 12. Osobitné ustanovenia pre podnikateľov</h2>
  <ol>
    <li>Na kúpu podnikateľom sa články 7, 8 ods. 1 a 11 ods. 2 nevzťahujú a vzťah sa riadi Obchodným zákonníkom.</li>
    <li>Nebezpečenstvo škody na tovare prechádza na podnikateľa odovzdaním tovaru prvému dopravcovi, pri dovoze a inštalácii predávajúcim odovzdaním tovaru na mieste inštalácie.</li>
    <li>Podnikateľ je povinný tovar prehliadnuť pri prevzatí a zjavné vady oznámiť predávajúcemu najneskôr do 3 pracovných dní od prevzatia. Skryté vady oznámi bez zbytočného odkladu po ich zistení.</li>
    <li>Predávajúci poskytuje podnikateľovi záruku za akosť 12 mesiacov od dodania. Predávajúci si vyberie, či vadu odstráni opravou alebo výmenou. Zľava alebo odstúpenie od zmluvy prichádzajú do úvahy, len ak vadu nemožno odstrániť.</li>
    <li>Predávajúci zodpovedá podnikateľovi len za skutočnú škodu, ktorú v čase uzavretia zmluvy predvídal alebo ktorú bolo možné predvídať. Nezodpovedá za ušlý zisk ani za nepriame škody, ako je výpadok prevádzky, ak to zákon pripúšťa.</li>
    <li>Pri omeškaní s platbou môže predávajúci požadovať úroky z omeškania podľa Obchodného zákonníka.</li>
  </ol>

  <h2 id="poukazy">Článok 13. Darčekové poukazy</h2>
  <ol>
    <li>Predávajúci predáva darčekové poukazy v hodnote od 20 do 5 000 € v celých eurách. Poukaz sa platí platobnou kartou alebo cez Apple Pay či Google Pay prostredníctvom Stripe. Zmluva o kúpe poukazu je uzavretá doručením potvrdenia o platbe.</li>
    <li>Po zaplatení sa kupujúcemu zobrazí kód poukazu a predávajúci ho zašle na e-mail uvedený pri kúpe spolu s odkazom na poukaz na tlač. Za odovzdanie kódu tretej osobe zodpovedá kupujúci.</li>
    <li>Poukaz platí 12 mesiacov odo dňa kúpy. Dátum konca platnosti je uvedený na poukaze. Po jeho uplynutí poukaz zaniká bez náhrady, ak nejde o prípad podľa ods. 7.</li>
    <li>Poukaz je jednorazový a uplatní sa pri jednej objednávke na webovej stránke predávajúceho zadaním kódu na platobnej stránke v poli „Pridať propagačný kód“. Hodnota poukazu sa odpočíta od celkovej ceny objednávky. Ak je cena objednávky vyššia, rozdiel kupujúci doplatí. Ak je nižšia, nevyužitá časť hodnoty prepadá a nevracia sa.</li>
    <li>Poukaz je prenosný a uplatniť ho môže ktokoľvek, kto pozná kód. Predávajúci nezodpovedá za zneužitie kódu, ktorý kupujúci alebo obdarovaný zverejnil alebo stratil. Poukaz nemožno vymeniť za hotovosť, a to ani čiastočne.</li>
    <li>Spotrebiteľ môže od zmluvy o kúpe poukazu odstúpiť bez uvedenia dôvodu do 14 dní od jej uzavretia, ak poukaz ešte nebol uplatnený. Predávajúci vráti zaplatenú sumu do 14 dní rovnakým spôsobom, akým bola zaplatená, a kód zneplatní. Na odstúpenie možno použiť <a href="odstupenie-od-zmluvy.html#online">online formulár</a>.</li>
    <li>Ak spotrebiteľ odstúpi od zmluvy o tovare, ktorý bol celkom alebo sčasti zaplatený poukazom, predávajúci vráti hodnotu zaplatenú poukazom vydaním nového poukazu v rovnakej hodnote s novou dobou platnosti, pokiaľ sa s kupujúcim nedohodnú inak. Peňažnú časť platby vráti spôsobom podľa článku 7.</li>
    <li>Pri uplatnení poukazu sa uplatňujú všetky ostatné ustanovenia týchto podmienok, najmä o dodaní, odstúpení od zmluvy a zodpovednosti za vady.</li>
  </ol>

  <h2 id="zlava">Článok 14. Klientska zóna a uvítacia zľava</h2>
  <ol>
    <li>Kupujúci si môže na webovej stránke bezplatne založiť účet (klientsku zónu). Nákup je možný aj bez účtu.</li>
    <li>Kupujúci, ktorý si založil účet a udelil súhlas so zasielaním noviniek e-mailom, má nárok na uvítaciu zľavu 5 % z ceny prvej objednávky tovaru vrátane dopravy. Zľava sa uplatní v pokladni, ak je kupujúci prihlásený a objednáva na e-mail svojho účtu.</li>
    <li>Zľavu možno využiť raz. Nevzťahuje sa na kúpu darčekových poukazov a nedá sa spojiť s darčekovým poukazom ani inou zľavou v tej istej objednávke. Ak kupujúci súhlas so zasielaním noviniek odvolá pred prvou objednávkou, nárok na zľavu zaniká.</li>
    <li>Pri odstúpení od zmluvy vráti predávajúci sumu, ktorú kupujúci skutočne zaplatil. Nárok na uvítaciu zľavu sa neobnovuje.</li>
  </ol>
  <h2>Článok 15. Záverečné ustanovenia</h2>
  <ol>
    <li>Zmluva a tieto podmienky sa riadia právom Slovenskej republiky. Spotrebiteľ tým nestráca ochranu, ktorú mu poskytujú kogentné ustanovenia práva štátu jeho obvyklého pobytu.</li>
    <li>Predávajúci nezodpovedá za omeškanie ani nesplnenie povinností spôsobené okolnosťami vylučujúcimi zodpovednosť (vyššia moc), napríklad živelnou udalosťou, epidémiou, výpadkom dodávok od výrobcu alebo prepravcu či zásahom orgánu verejnej moci. O takej okolnosti kupujúceho bez zbytočného odkladu informuje.</li>
    <li>Ak je niektoré ustanovenie týchto podmienok neplatné alebo neúčinné, ostatné ustanovenia zostávajú v platnosti.</li>
    <li>Predávajúci môže tieto podmienky meniť. Na už odoslané objednávky sa použije znenie platné v čase ich odoslania.</li>
    <li>Súčasťou podmienok sú <a href="reklamacny-poriadok.html">reklamačný poriadok</a>, <a href="odstupenie-od-zmluvy.html">poučenie a formulár na odstúpenie od zmluvy</a> a <a href="ochrana-sukromia.html">informácie o ochrane osobných údajov</a>.</li>
  </ol>'''


def complaints_html():
    pick = SHOP["pickup_address"] or SITE["address"]
    return f'''
  <p class="muted">Platný a účinný od {EFFECTIVE}. Je súčasťou <a href="obchodne-podmienky.html">obchodných podmienok</a>.</p>

  <h2>1. Kto a za čo zodpovedá</h2>
  <ol>
    <li>Predávajúci: {seller_block()}</li>
    <li>Predávajúci zodpovedá spotrebiteľovi za akúkoľvek vadu, ktorú má tovar v čase dodania a ktorá sa prejaví do 24 mesiacov od dodania (zákonná zodpovednosť za vady). Ak sa vada prejaví v tejto dobe, predpokladá sa, že ju tovar mal už pri dodaní, ak sa nepreukáže opak alebo ak tento predpoklad nie je zlučiteľný s povahou tovaru alebo vady.</li>
    <li>Po prvom odstránení vady opravou sa doba zodpovednosti za vady celého tovaru predlžuje o 12 mesiacov. Predĺženie sa uplatní raz.</li>
    <li>Záruka výrobcu, ak ju výrobca poskytuje, platí popri zákonnej zodpovednosti predávajúceho a neobmedzuje ju.</li>
    <li>Predávajúci nezodpovedá za vady, ktoré vznikli bežným opotrebením, nesprávnou inštaláciou, ktorú nevykonal predávajúci, zásahom tretej osoby, používaním v rozpore s návodom (najmä prevádzka chladiča bez vody, bez filtra alebo pri zamrznutí, nedostatočná údržba a dezinfekcia vody), vonkajšími vplyvmi (prepätie, živelná udalosť) alebo mechanickým poškodením po prevzatí. Ak bola pre takúto vadu poskytnutá zľava, kupujúci ju nemôže reklamovať.</li>
  </ol>

  <h2>2. Ako vadu reklamovať (vytknúť)</h2>
  <ol>
    <li>Vadu vytkni predávajúcemu do dvoch mesiacov od jej zistenia, najneskôr do uplynutia doby podľa bodu 1.</li>
    <li>Napíš na {EMAIL} alebo zavolaj na {SITE["phone"]}. Uveď meno, číslo objednávky, opis vady a čo navrhuješ (opravu alebo výmenu). Pomôžu fotky alebo video.</li>
    <li>Malý tovar (napríklad tempo., ruby. glow, panely RL PRO 100 až 600) pošli na adresu predávajúceho alebo prines do OFF. Studio na adrese {pick}. Vane, chladič a veľké panely neposielaj. Predávajúci vadu posúdi na diaľku alebo u teba a dohodne ďalší postup.</li>
    <li>Prijatie reklamácie ti predávajúci bezodkladne potvrdí e-mailom. V potvrdení uvedie lehotu, v ktorej vadu odstráni.</li>
  </ol>

  <h2>3. Tvoje práva a lehoty</h2>
  <ol>
    <li>Pri vade si môžeš vybrať opravu alebo výmenu tovaru. Predávajúci môže navrhnúť iný spôsob, ak by zvolený spôsob nebol možný alebo by bol v porovnaní s druhým neprimerane nákladný.</li>
    <li>Predávajúci vadu odstráni v primeranej lehote, najneskôr do 30 dní od vytknutia, ak dlhšia lehota nie je odôvodnená objektívnym dôvodom, ktorý predávajúci nemôže ovplyvniť (napríklad dodanie náhradného dielu od výrobcu).</li>
    <li>Ak predávajúci vadu neodstráni, odmietne ju odstrániť, vada sa prejaví znova, je závažná, alebo je zrejmé, že ju predávajúci neodstráni včas alebo bez značných ťažkostí, môžeš žiadať primeranú zľavu alebo odstúpiť od zmluvy. Pri nepodstatnej vade od zmluvy odstúpiť nemôžeš.</li>
    <li>Oprava, výmena, doprava a demontáž či inštalácia súvisiaca s oprávnenou reklamáciou sú pre teba bezplatné.</li>
    <li>O vybavení reklamácie ti predávajúci vydá písomný doklad (e-mailom). Ak reklamáciu zamietne, písomne uvedie dôvody.</li>
  </ol>

  <h2>4. Podnikatelia</h2>
  <ol>
    <li>Pre kupujúceho podnikateľa platí článok 12 <a href="obchodne-podmienky.html">obchodných podmienok</a>: záruka za akosť 12 mesiacov, povinnosť prehliadky pri prevzatí a oznámenie zjavných vád do 3 pracovných dní.</li>
  </ol>

  <h2>5. Spory</h2>
  <ol>
    <li>Ak nie si spokojný s vybavením reklamácie, postupuj podľa článku 11 <a href="obchodne-podmienky.html">obchodných podmienok</a> (žiadosť o nápravu, alternatívne riešenie sporu cez SOI alebo iný oprávnený subjekt).</li>
  </ol>'''


def withdrawal_html():
    return f'''
  <p class="muted">Ako spotrebiteľ môžeš od zmluvy odstúpiť bez udania dôvodu do 14 dní od prevzatia tovaru. Podrobnosti sú v článku 7 <a href="obchodne-podmienky.html">obchodných podmienok</a>.</p>

  <div class="wd" data-withdraw>
    <h2 id="online">Odstúpiť od zmluvy tu</h2>
    <form class="form wd-form" novalidate data-wd-form>
      <div class="grid">
        <label class="field"><span class="label">Meno a priezvisko</span><input name="name" autocomplete="name" required></label>
        <label class="field"><span class="label">Číslo objednávky</span><input name="order" placeholder="napríklad OL-261203-AB12" required></label>
        <label class="field"><span class="label">E-mail na potvrdenie</span><input type="email" name="email" autocomplete="email" required></label>
      </div>
      <label class="field"><span class="label">Ktorý tovar vraciaš <span class="opt">nepovinné, ak nevraciaš celú objednávku</span></span><textarea name="items" rows="2"></textarea></label>
      <label class="field"><span class="label">IBAN na vrátenie peňazí <span class="opt">nepovinné, inak vrátime rovnakým spôsobom, akým si platil</span></span><input name="iban" autocomplete="off"></label>
      <p class="form-error" role="alert" data-wd-error hidden></p>
      <button class="btn btn-white btn-lg" type="submit" style="align-self:flex-start">Pokračovať</button>
    </form>
    <div class="wd-confirm" data-wd-confirm hidden>
      <p>Skontroluj údaje. Kliknutím na tlačidlo nižšie odstúpiš od zmluvy.</p>
      <ul class="wd-sum" data-wd-sum></ul>
      <div style="display:flex;flex-wrap:wrap;gap:10px">
        <button class="btn btn-white btn-lg" type="button" data-wd-send>Potvrdiť odstúpenie od zmluvy</button>
        <button class="btn btn-outline btn-lg" type="button" data-wd-back>Upraviť</button>
      </div>
      <p class="form-error" role="alert" data-wd-send-error hidden></p>
    </div>
    <div class="wd-done" data-wd-done hidden tabindex="-1">
      <h3>Odstúpenie od zmluvy sme prijali<span class="dot">.</span></h3>
      <ul class="wd-sum" data-wd-result></ul>
      <p data-wd-mail></p>
      <p>Tovar nám vráť do 14 dní. Pri vaniach, chladiči a veľkých paneloch sa ti ozveme a dohodneme vyzdvihnutie.</p>
    </div>
  </div>
  <form name="odstupenie" data-netlify="true" netlify-honeypot="bot-field" hidden>
    <input name="bot-field"><input name="potvrdenie"><input name="cas"><input name="meno"><input name="objednavka"><input name="email"><input name="iban"><textarea name="tovar"></textarea>
  </form>

  <h2>Poučenie o práve na odstúpenie od zmluvy</h2>
  <p>Máš právo odstúpiť od tejto zmluvy bez uvedenia dôvodu v lehote 14 dní. Lehota na odstúpenie plynie 14 dní odo dňa, keď ty alebo tebou určená tretia osoba okrem dopravcu prevezme tovar. Ak sa tovar dodáva po častiach, lehota plynie od prevzatia poslednej časti.</p>
  <p>Na uplatnenie práva na odstúpenie nás informuj o svojom rozhodnutí odstúpiť od zmluvy jednoznačným vyhlásením: cez funkciu „Odstúpiť od zmluvy tu“ vyššie, e-mailom na {EMAIL} alebo listom na adresu {SITE["company"]}, {SITE["address"]}. Môžeš použiť aj vzorový formulár nižšie, nie je to však povinné. Lehota je zachovaná, ak oznámenie o odstúpení odošleš pred jej uplynutím.</p>
  <p><b>Dôsledky odstúpenia:</b> Vrátime ti všetky platby, ktoré si uhradil v súvislosti s uzavretím zmluvy, najmä kúpnu cenu vrátane nákladov na doručenie (okrem dodatočných nákladov, ak si zvolil iný než najlacnejší ponúkaný spôsob doručenia), najneskôr do 14 dní odo dňa doručenia oznámenia o odstúpení. Platby vrátime rovnakým spôsobom, aký si použil pri platbe, ak sa nedohodneme inak, a bez ďalších poplatkov. Platbu nie sme povinní vrátiť skôr, ako dostaneme tovar späť alebo kým nepreukážeš, že si ho odoslal, okrem prípadu, keď sme navrhli, že si tovar vyzdvihneme sami.</p>
  <p>Tovar nám vráť najneskôr do 14 dní odo dňa odstúpenia. Priame náklady na vrátenie tovaru znášaš ty. Pri tovare, ktorý nemožno vrátiť poštou, odhadujeme náklady na vyzdvihnutie takto: vane frostbox. {RETURN_COST["tub"]} €, Chiller Ultra, panely RL PRO 1000, 1200, 2000 a stojan MS 300 PRO {RETURN_COST["big"]} €, podložka drops. {RETURN_COST["mat"]} €. Zodpovedáš za akékoľvek zníženie hodnoty tovaru v dôsledku zaobchádzania s ním nad rámec potrebný na zistenie jeho povahy, vlastností a funkčnosti.</p>
  <p><b>Výnimky:</b> Odstúpiť nemožno pri tovare zhotovenom podľa tvojich osobitných požiadaviek (napríklad vaňa s logom na mieru) a pri tovare v ochrannom obale, ktorý nie je vhodné vrátiť z hygienických dôvodov, ak bol obal po dodaní porušený (maska ruby. glow, kompresné nohavice tempo.).</p>

  <h2>Vzorový formulár na odstúpenie od zmluvy</h2>
  <p>(Vyplň a pošli tento formulár len vtedy, ak chceš odstúpiť od zmluvy a nepoužiješ funkciu vyššie.)</p>
  <p>Komu: {SITE["company"]}, {SITE["address"]}, e-mail: {EMAIL}</p>
  <p>Týmto oznamujem, že odstupujem od zmluvy na tento tovar: ______________________________</p>
  <p>Dátum objednania / dátum prevzatia: ______________________________</p>
  <p>Číslo objednávky: ______________________________</p>
  <p>Meno a priezvisko spotrebiteľa: ______________________________</p>
  <p>Adresa spotrebiteľa: ______________________________</p>
  <p>Podpis spotrebiteľa (iba ak sa tento formulár podáva v listinnej podobe): ______________________________</p>
  <p>Dátum: ______________________________</p>'''
