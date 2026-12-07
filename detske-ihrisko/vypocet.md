# Statický výpočet – detské ihrisko (v10, so stredovými stĺpmi)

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
- Trámy 160×200: **0.41** (rozhoduje strešná sieť + zaťaženie pneumatík; M = 4.4 kNm / 1.4 kNm)
- Stĺpy 160×160: **0.38** (U9_windX)
- Vzpery 80×80: **0.21** (N = 10.5 kN, kc = 0.94)
- Šmyk trámov: **0.27** (Vmax = 8.4 kN)
- Reakcie v pätách: tlak max 5.6 kN, ťah max 2.8 kN (U8_windZ), vodorovne max 1.4 kN
- Porovnanie bez / so stredovými stĺpmi (rovnaké zaťaženia): trámy 0.56 → 0.41, stĺpy 0.56 → 0.38, vzpery 0.38 → 0.21; zvislý priehyb trámu 2.4 → 0.3 mm; max. tlak v päte 9.7 → 5.6 kN. Ťah v päte od vetra sa nezmenil (≈2,7 kN), preto základy ostávajú 500×500×800.
- Stredový stĺp neberie bočný ťah strešnej siete (kĺbová päta); ten ostáva na trámoch (slabá os). Pevné votknutie stredových pätiek by znížilo využitie len o ďalších ~0,04 a vyžaduje momentový základ, preto sa neodporúča.
- Priehyby (SLS): zvislo 0.3 mm (limit L/200 = 20 mm), vodorovne max 3.9 mm (H/150 = 16 mm)

## Základy
6 základov 500×500×800 mm: vlastná tiaž 4,8 kN × 0,9 = 4,3 kN > ťah 2.8 kN (využitie ≈ 0,65 s rezervou pre trenie). Zemný tlak ≈ 22 kPa → vyhovuje aj pre slabšiu zeminu. Hĺbka 800 mm je minimum pre premŕzanie; overiť na mieste.

## Detaily
- Priečle rebríka Ø34 agát/dub: M = 1,5 kN × 0,5 m / 6 = 0,125 kNm, σ ≈ 32 MPa < fm,d ≈ 38 MPa (agát, fm,k≈70, predpoklad). Pôvodné Ø30 pri tomto zaťažení nevyhovuje → zmena. Alternatíva: oceľová trubka Ø33,7×3,2.
- Reťaz pneumatík: ULS 6 kN → nerez Ø8 nemá dostatočnú rezervu, použiť Ø10.
- Zavesenie hojdačky: tlak pod podložkou 80×80×8: 5,3 kN / 64 cm² = 0,8 MPa < fc,90,d·kc,90 ≈ 1,7 MPa.
- Lezecká stena: výstuhy 45×120 po 0,5 m: σ ≈ 3 MPa (využitie < 0,3); preglejka 18 mm pri rozpätí 0,5 m cca 0,5.

## Čo nie je overené
Model je moja výpočtová pomôcka, nie certifikovaný projekt. Neoverené: skutočné vlastnosti materiálu, spojenie trám–stĺp (návrh: pol-drážka na oceľovej hlavici), zemina, vzdialenosti podľa EN 1176-1/-2 pre dopadovú plochu, krútenie trámov, lokálne tlaky lán. Pred stavbou je vhodné posúdenie statikom a kontrola podľa EN 1176.
