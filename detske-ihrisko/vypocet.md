# Statický výpočet – detské ihrisko (v11, stredové stĺpy, tesárske spoje)

Metóda: priestorový prútový model (PyNite FEM, `statika.py`), Eurocode 5, drevo C24, trieda použitia 3, γM = 1,3, kmod = 0,7 (všetky premenné/dynamické zaťaženia, konzervatívne).

Návrhové pevnosti: fm,d = 12.9 MPa; fv,d = 1.44 MPa (kcr 0,67); fc,0,d = 11.3 MPa.

## Zaťaženia (charakteristické)
- Vlastná tiaž C24 4,2 kN/m³ (γG 1,35)
- Strecha (sieť): 12 kN dynamicky v 3 rozdeleniach (A: protiľahlé body predného a zadného trámu) + ťah siete (10 kN, priehyb 0,2 m → H ≈ 23 kN: 2,9 kN/m predný/zadný trám, 1,2 kN/m bočné)
- Hojdačka (každá): Fv 3,5 kN, Fh 1,2 kN v oboch smeroch
- Pneumatiky (x = 1550, 2450): 4 kN na stĺpec, + 0,8 kN vodorovne
- Lezecká stena: 2,5 kN zvisle + 1,2 kN von; predné siete 1,0 kN von
- Vietor (EN 1991-1-4, vb,0 26 m/s, terén II – predpoklad): 3,6 kN na stenu, 6 kN bokom
- γQ 1,5; vietor ako sprievodné 0,6
- Päty stĺpov modelované ako kĺbové (konzervatívne), tuhosť zabezpečujú kolenné vzpery

## Výsledky (využitie, 1,0 = limit)
- Trámy 160×200: **0.42** (rozhoduje strešná sieť + zaťaženie pneumatík; M = 4.5 kNm / 1.5 kNm)
- Stĺpy 160×160: **0.36** (U9_windX)
- Vzpery 80×80: **0.21** (N = 10.7 kN, kc = 0.93)
- Šmyk trámov: **0.27** (Vmax = 8.5 kN)
- Reakcie v pätách: tlak max 5.7 kN, ťah max 2.8 kN (U8_windZ), vodorovne max 1.5 kN
- Porovnanie bez / so stredovými stĺpmi (rovnaké zaťaženia): trámy 0.56 → 0.42, stĺpy 0.56 → 0.36, vzpery 0.38 → 0.21; zvislý priehyb trámu 2.4 → 0.4 mm; max. tlak v päte 9.7 → 5.7 kN. Ťah v päte od vetra sa nezmenil (≈2,7 kN), preto základy ostávajú 500×500×800.
- Stredový stĺp neberie bočný ťah strešnej siete (kĺbová päta); ten ostáva na trámoch (slabá os). Pevné votknutie stredových pätiek by znížilo využitie len o ďalších ~0,04 a vyžaduje momentový základ, preto sa neodporúča.
- Priehyby (SLS): zvislo 0.4 mm (limit L/200 = 20 mm), vodorovne max 3.9 mm (H/150 = 16 mm)

## Spoje (tesárske, bez kovových dielcov)
- Roh: polodrážka 160×160×100 s čapom 80×80×190 a dvoma kolíkmi Ø20. Kolík (agát/dub, odhad podľa EN 1995-1-1, Johansen, ρk 350 kg/m³, kmod 0,7): ≈ 8 kN na rovinu šmyku → ťah v päte 2.8 kN je využitý ≈ 0,2.
- Šmyk v polodrážke (EN 1995-1-1, 6.5.2): V = 8.5 kN (horná hranica zo všetkých kombinácií, vrátane vodorovného šmyku), kv ≈ 0,71 → využitie ≈ 0,8. Spoj je najcitlivejším miestom konštrukcie, preto vlhkosť dreva < 18 % a bez trhlín v mieste zárezu.
- Stredový stĺp: čap 80×80×100 v dutine trámu oslabuje prierez o ≈ 30 %. Moment nad stredovým stĺpom 3.8 kNm → σ ≈ 5.1 MPa pri fm,d 12.9 MPa → využitie ≈ 0.40.
- Vzpery: čapy 40×60×50 s kolíkmi Ø16; max. osová sila 10.7 kN (tlak), vzpera využitá 0.21. Kolíky Ø16 prenesú ≈ 5 kN na rovinu šmyku, vzpera ich zaťažuje len čiastočne (zvyšok tlak na dosadacej ploche 113×80 mm).

## Základy
6 základov 500×500×800 mm: vlastná tiaž 4,8 kN × 0,9 = 4,3 kN > ťah 2.8 kN (využitie ≈ 0,65 s rezervou pre trenie). Zemný tlak ≈ 23 kPa → vyhovuje aj pre slabšiu zeminu. Hĺbka 800 mm je minimum pre premŕzanie; overiť na mieste.

## Detaily
- Priečle rebríka Ø34 agát/dub: M = 1,5 kN × 0,5 m / 6 = 0,125 kNm, σ ≈ 32 MPa < fm,d ≈ 38 MPa (agát, fm,k≈70, predpoklad). Pôvodné Ø30 pri tomto zaťažení nevyhovuje → zmena. Alternatíva: oceľová trubka Ø33,7×3,2.
- Reťaz pneumatík: ULS 6 kN → nerez Ø8 nemá dostatočnú rezervu, použiť Ø10.
- Zavesenie hojdačky: tlak pod podložkou 80×80×8: 5,3 kN / 64 cm² = 0,8 MPa < fc,90,d·kc,90 ≈ 1,7 MPa.
- Lezecká stena: výstuhy 45×120 po 0,5 m: σ ≈ 3 MPa (využitie < 0,3); preglejka 18 mm pri rozpätí 0,5 m cca 0,5.

## Čo nie je overené
Vzpery sú v modeli pod 45° s vodorovným priemetom 550 mm (rohy) a 300 mm (stred). Model je moja výpočtová pomôcka, nie certifikovaný projekt. Neoverené: skutočné vlastnosti materiálu, spojenie trám–stĺp (návrh: pol-drážka na oceľovej hlavici), zemina, vzdialenosti podľa EN 1176-1/-2 pre dopadovú plochu, krútenie trámov, lokálne tlaky lán. Pred stavbou je vhodné posúdenie statikom a kontrola podľa EN 1176.
