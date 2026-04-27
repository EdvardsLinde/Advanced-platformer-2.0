# Programmatūras Prasību Specifikācija (SRS)
## Platformer Adventure

**Autors:** Edvards Linde  
**Versija:** 1.0  
**Datums:** 2026-04-24

---

## 1. Projekta mērķis

Izveidot 2D platformera videospēli Python valodā ar Pygame grafisko bibliotēku. Spēlētājs kontrolē varoni, kas lēkā pa platformām, vāc monētas, izvairās no ienaidniekiem un sasniedz katra līmeņa mērķi (karogu). Spēlei ir 2 līmeņi ar pieaugošu grūtību.

---

## 2. Mērķauditorija

- **Vecums:** 10–20 gadi  
- **Tehniskie priekšnosacījumi:** Windows 10/11 dators ar Python 3.10+  
- **Spēļu pieredze:** nav nepieciešama — vadība ir intuitīva

---

## 3. Funkcionālās prasības

| ID | Prasība | Prioritāte |
|----|---------|-----------|
| FR-01 | Spēlētājs kustas pa kreisi/pa labi ar bultiņu taustiņiem vai WASD | Augsta |
| FR-02 | Spēlētājs lēkā ar SPACE, W vai bultiņu augšup | Augsta |
| FR-03 | Gravitācija pievelk spēlētāju uz leju katrā kadrā | Augsta |
| FR-04 | Spēlētājs neiziet cauri platformām (sadursmes noteikšana) | Augsta |
| FR-05 | Monētu savākšana piešķir +10 punktus | Vidēja |
| FR-06 | Nolēkšana uz ienaidnieka nogalina to un piešķir +20 punktus | Vidēja |
| FR-07 | Saskarsme ar ienaidnieku no sāna atņem 1 dzīvību | Augsta |
| FR-08 | Neaizskaramības logs (1,5 s) pēc ievainojuma novērš vairākus tūlītējus triecienus | Vidēja |
| FR-09 | Nokrišana zemāk par ekrānu atņem 1 dzīvību un atjauno spēlētāju | Augsta |
| FR-10 | Karogu sasniegšana beidz pašreizējo līmeni | Augsta |
| FR-11 | Pēc 2 līmeņu pabeigšanas tiek rādīts uzvaras ekrāns | Augsta |
| FR-12 | 0 dzīvību gadījumā tiek rādīts "Game Over" ekrāns | Augsta |
| FR-13 | Galvenā izvēlne ar nosaukumu un vadības aprakstu | Vidēja |
| FR-14 | HUD rāda pašreizējo rezultātu, dzīvību skaitu un līmeni | Vidēja |

---

## 4. Nefunkcionālās prasības

| ID | Prasība |
|----|---------|
| NF-01 | Spēle darbojas ar stabilu 60 FPS |
| NF-02 | Ekrāna izmērs: 1000 × 600 pikseļi |
| NF-03 | Kods atbilst PEP 8 standartam |
| NF-04 | Spēle sākas mazāk nekā 2 sekundēs |
| NF-05 | Kods sadalīts vismaz 5 moduļos ar skaidrām atbildībām |

---

## 5. Tehniskie ierobežojumi

- **Valoda:** Python 3.10+  
- **Bibliotēka:** pygame ≥ 2.0.0  
- **Operētājsistēma:** Windows 10/11  
- **Aparatūra:** minimums 2 GB RAM, jebkura grafiskā karte ar OpenGL atbalstu

---

## 6. Sistēmas robeža

Spēle darbojas tikai lokāli — nav tīkla savienojuma, servera vai datu bāzes. Visi spēles dati (līmeņi, iestatījumi) glabājas Python koda moduļos.

---

## 7. Ārējās atkarības

| Bibliotēka | Versija | Izmantojums |
|-----------|---------|------------|
| pygame | ≥ 2.0.0 | Logs, ievade, renderēšana, sadursmes |

---

## 8. Potenciālie riski

| Risks | Ietekme | Mazināšana |
|-------|---------|-----------|
| Pygame nav uzstādīts | Augsta | `requirements.txt` + `pip install pygame` instrukcija |
| Python versija < 3.10 | Vidēja | `player.py` izmanto `|` tipu savienojumu — aizstādāms ar `Optional` vecākām versijām |
| Ekrāna izšķirtspēja < 1000px | Zema | Fiksēts 1000×600 logs, nav full-screen |
