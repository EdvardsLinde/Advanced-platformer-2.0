# Platformer Adventure

2D platformer spēle Python valodā, izmantojot Pygame bibliotēku.

## Uzstādīšana (Setup)

```bash
pip install pygame
python main.py
```

## Vadība (Controls)

| Taustiņš | Darbība |
|----------|---------|
| `←` / `A` | Kustēties pa kreisi |
| `→` / `D` | Kustēties pa labi |
| `SPACE` / `W` / `↑` | Lēkt |
| `ESC` | Pauze / Galvenā izvēlne |

## Spēles apraksts

- Savāc monētas (+10 punkti katrai)
- Nolēc uz ienaidnieka galvas, lai to nogalinātu (+20 punkti)
- Pieskariens ienaidniekam no sāna atņem dzīvību
- Nokrišana zemāk par ekrānu atņem dzīvību un atjauno spēlētāju
- Sasniedz zaļo karogu, lai pārietu uz nākamo līmeni
- Spēlei ir 2 līmeņi; pēc abu pabeigšanas — uzvara

## Moduļu arhitektūra

```
settings.py  ─── konstantes (krāsas, fizika, ātrumi)
    │
    ├─► sprites.py  ─── Platform, Coin, Flag, Enemy klases
    ├─► player.py   ─── Player klase (ievade, fizika, bojājumi)
    ├─► levels.py   ─── līmeņu dati (platformu, monētu, ienaidnieku pozīcijas)
    └─► main.py     ─── Game klase (spēles cilpa, stāvokļu mašīna, renderēšana)
```

## Loģiskie lēmumu punkti (≥ 7, prasīts uzdevumā)

| # | Kur | Lēmums |
|---|-----|--------|
| 1 | `player.py:_process_input` | Kustību virziens no tastatūras ievades |
| 2 | `player.py:_process_input` | Lēkšana atļauta tikai uz zemes (`on_ground`) |
| 3 | `player.py:_apply_gravity` | Kritiena ātrums nepārsniedz `MAX_FALL_VEL` |
| 4 | `player.py:_move_and_collide` | Horizontālā platformu sadursmes atrisināšana |
| 5 | `player.py:_move_and_collide` | Vertikālā sadursme — piezemēšanās vai galvas trieciens |
| 6 | `player.py:_tick_invincibility` | Mirgošana ik 10 kadrus neaizskaramības laikā |
| 7 | `player.py:take_damage` | Bojājums tiek ignorēts neaizskaramības laikā |
| 8 | `main.py:_is_stomp` | Nolēkšana uz ienaidnieka (nogalina) pret sānu triecienu (kaitē) |
| 9 | `main.py:_check_flag_reached` | Pēdējais līmenis → uzvara, citādi nākamais līmenis |
| 10 | `main.py:_check_fallen_off` | Nokrišana → atdzimšana vai "Game Over" |

## Autors

Edvards Linde
