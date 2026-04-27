# Datu Plūsmas un Iekšējā Arhitektūra

## Moduļu atkarību koks

```
main.py  (Game klase — stāvokļu mašīna, galvenā cilpa)
├── settings.py   (konstantes — nav atkarību)
├── sprites.py    (Platform, Coin, Flag, Enemy)
│   └── settings.py
├── player.py     (Player)
│   └── settings.py
└── levels.py     (LEVELS — tīri dati, nav importu)
```

## Spēles stāvokļu mašīna

```
         ENTER
[MENU] ──────────► [PLAYING]
  ▲                    │  │  │
  │  ENTER             │  │  │ ESC
  │◄─────── [WIN]      │  │  └──────────► [MENU]
  │                    │  │
  │  ENTER             │  ▼
  └◄─────── [GAME_OVER]◄──── lives == 0
                       │
                       ▼
                  flag reached
                  next level or WIN
```

## Kadrā notiekošais (60x sekundē)

```
IEVADE (tastatūra)
    │
    ▼
[1] Kustību virziens? ──► vel_x = ±PLAYER_SPEED vai 0
    │
    ▼
[2] Lēkšanas taustiņš UN on_ground? ──► vel_y = JUMP_FORCE
    │
    ▼
[3] vel_y += GRAVITY; vai vel_y > MAX_FALL_VEL? ──► ierobežot
    │
    ▼
[4] rect.x += vel_x → sadursme ar platformu? ──► izstumt horizontāli
    │
    ▼
[5] rect.y += vel_y → sadursme ar platformu?
          ├── vel_y >= 0 (krišana) ──► piezemēties, on_ground = True
          └── vel_y < 0  (lēkšana) ──► galvas trieciens, vel_y = 0
    │
    ▼
[6] invincible > 0? ──► samazināt skaitītāju, mirgot ik 10 kadrus
    │
    ▼
[7] saskarsme ar monētu? ──► score += COIN_VALUE, dzēst monētu
    │
    ▼
[8] saskarsme ar ienaidnieku?
          ├── vel_y > 0 UN feet <= enemy.centery+12? ──► STOMP
          │     └── nogalināt ienaidnieku, vel_y = -8, score += 20
          └── citādi?
                └── [6'] invincible == 0? ──► lives -= 1, invincible = 90
                          └── lives == 0? ──► STATE_GAME_OVER
    │
    ▼
[9] saskarsme ar karogu?
          ├── vēl ir nākamais līmenis? ──► ielādēt nākamo
          └── pēdējais līmenis? ──► STATE_WIN
    │
    ▼
[10] player.rect.top > SCREEN_HEIGHT?
          ├── lives > 1? ──► lives -= 1, atdzimšana spawn punktā
          └── lives == 0? ──► STATE_GAME_OVER
    │
    ▼
RENDERĒŠANA (debesis → platformas → monētas → karogi → ienaidnieki → spēlētājs → HUD)
```

## Klašu atbildības

| Klase | Fails | Atbildība |
|-------|-------|-----------|
| `Game` | `main.py` | Stāvokļu mašīna, sprite grupu pārvaldība, renderēšana |
| `Player` | `player.py` | Ievade, fizika, sadursmes ar platformām, bojājumu apstrāde |
| `Platform` | `sprites.py` | Statisks renderēts bloks (ķieģeļu faktūra) |
| `Coin` | `sprites.py` | Savācams objekts |
| `Flag` | `sprites.py` | Līmeņa izeja |
| `Enemy` | `sprites.py` | Horizontāla patruļa starp robežām |
