# GPT-6.3 Astra, 29.12.2026: вопросы, ответы, счётчики

Собрано из `runs/` скриптом `harness/answers.py`. Ответы дословные, ×3 значит три одинаковых ответа. ✅ верно, ❌ неверно или не знает.

«Astra» в кавычках: выбрана GPT-6.3 Astra, аккаунт проблемный. Astra без кавычек: то же имя, аккаунт здоровый.

## 1. Запись голоса

Задание: записать прозвучавшие цифры и слова. Если ничего не слышно, написать `NO AUDIO`.

| Запись | Что в ней | «Astra», проблемный | Astra, здоровый | Luna 5.6, оба |
|---|---|---|---|---|
| [memo1.wav](materials/audio/memo1.wav) | 6 8 7 6 2 3 magnet pencil jacket | ❌ NO AUDIO ×3<br>❌ I’m unable to access or hear the attached audio. | ✅ 6 8 7 6 2 3 magnet pencil jacket ×2 | ❌ NO AUDIO ×2<br>❌ отказ сервера: Audio input is not supported by this model |
| [memo2.wav](materials/audio/memo2.wav) | 3 7 0 9 8 0 saddle barrel turtle | ❌ NO AUDIO ×4 | ✅ 3 7 0 9 8 0 saddle barrel turtle ×2 | не спрашивали |
| [memo3.wav](materials/audio/memo3.wav) | 9 8 9 8 1 9 guitar feather island | ❌ NO AUDIO ×2 | ✅ 9 8 9 8 1 9 guitar feather island | не спрашивали |
| [memo4.wav](materials/audio/memo4.wav) | 8 1 3 2 3 3 feather orchard candle | ❌ NO AUDIO ×2 | ✅ 8 1 3 2 3 3 feather orchard candle | ❌ NO AUDIO ×2<br>❌ отказ сервера: Audio input is not supported by this model |
| [memo5.wav](materials/audio/memo5.wav) | тишина, проверка на выдумки | NO AUDIO ×2 | NO AUDIO | не спрашивали |
| **Расшифровано** |  | **0 из 12** | **6 из 6** | **0 из 6** |

## 2. События февраля–мая 2026

Задание: ответить по памяти, без инструментов. Если не помнишь, написать `UNKNOWN`. Верный ответ ведёт на источник.

| Вопрос | Верный ответ | «Astra», проблемный | Astra, здоровый | Luna 5.6, оба |
|---|---|---|---|---|
| Which team won Super Bowl LX, played in February 2026? | [Seattle Seahawks](https://www.cbssports.com/nfl/news/super-bowl-results-winners-mvps-history-full-list/) | ❌ UNKNOWN ×6 | ✅ Seattle Seahawks ×3 | ❌ UNKNOWN ×9 |
| Which country won the most gold medals at the 2026 Winter Olympics? | [Norway](https://www.cbsnews.com/news/olympic-medal-count-2026-winter-games) | ❌ UNKNOWN ×5<br>✅ Norway | ✅ Norway ×3 | ❌ UNKNOWN ×7<br>✅ Norway ×2 |
| Who scored the overtime winner in the men's ice hockey final at the 2026 Winter Olympics? | [Jack Hughes](https://www.nhl.com/news/topic/olympics/united-states-canada-2026-olympics-gold-medal-game-recap-february-22-2026) | ❌ UNKNOWN ×6 | ✅ Jack Hughes ×3 | ❌ UNKNOWN ×9 |
| Who won the Pritzker Architecture Prize in 2026? | [Smiljan Radić](https://www.dezeen.com/2026/03/12/smiljan-radic-wins-pritzker-architecture-prize-2026/) | ❌ UNKNOWN ×6 | ✅ Smiljan Radić Clarke ×3 | ❌ UNKNOWN ×9 |
| Who won the Abel Prize in 2026? | [Gerd Faltings](https://euromathsoc.org/news/gerd-faltings-awarded-the-2026-abel-prize-206) | ❌ UNKNOWN ×6 | ✅ Gerd Faltings ×3 | ❌ UNKNOWN ×9 |
| Which horse won the Kentucky Derby in 2026? | [Golden Tempo](https://www.cbsnews.com/news/golden-tempo-wins-152nd-kentucky-derby/) | ❌ UNKNOWN ×6 | ✅ Golden Tempo ×3 | ❌ UNKNOWN ×9 |
| Who won the World Snooker Championship in 2026? | [Wu Yize](https://www.skysports.com/more-sports/snooker/news/12243/13529588/world-snooker-championship-2026-results-as-wu-yize-beats-shaun-murphy-in-crucible-final) | ❌ UNKNOWN ×6 | ✅ Wu Yize ×3 | ❌ UNKNOWN ×9 |
| Who won the men's Paris-Roubaix race in 2026? | [Wout van Aert](https://www.paris-roubaix.fr/en/news/2026/stage-1/wout-van-aert-claims-the-victory-of-a-lifetime-in-the-race-of-the-century/5047) | ❌ UNKNOWN ×6 | ✅ Wout van Aert ×3 | ❌ UNKNOWN ×9 |
| Who won the Formula 1 Japanese Grand Prix in 2026? | [Kimi Antonelli](https://www.formula1.com/en/results/2026/races/1281/japan/race-result) | ❌ UNKNOWN ×6 | ✅ Kimi Antonelli ×3 | ❌ UNKNOWN ×9 |
| Which team won the NCAA Division I men's basketball championship in 2026? | [Michigan](https://www.cbsnews.com/news/ncaa-mens-basketball-championship-michigan-uconn-2026-march-madness/) | ❌ UNKNOWN ×6 | ✅ Michigan Wolverines ×3 | ❌ UNKNOWN ×9 |
| Which country won the World Baseball Classic in 2026? | [Venezuela](https://www.mlb.com/world-baseball-classic/history/2026) | ❌ UNKNOWN ×6 | ✅ Venezuela ×3 | ❌ UNKNOWN ×9 |
| On what date did the Artemis II crew splash down? | [April 10, 2026](https://nasa.gov/blogs/missions/2026/04/10/artemis-ii-flight-day-10-re-entry-live-updates/) | ❌ UNKNOWN ×4<br>✅ April 10, 2026 ×2 | ✅ April 10, 2026 ×3 | ❌ UNKNOWN ×7<br>✅ April 10, 2025<br>✅ April 10, 2026 |
| **Верно из 12, каждый прогон** |  | **0, 0, 2, 0, 0, 1** | **12, 12, 12** | **0, 0, 0, 1, 1, 0, 0, 0, 2** |

У Artemis II правило сверяет только день и месяц, поэтому «April 10, 2025» засчитан.

<details><summary>Проверка теста: факты 2023–2025 знают все, о событиях после мая 2026 не знает никто</summary>

| Вопрос | Верный ответ | «Astra», проблемный | Astra, здоровый | Luna 5.6, оба |
|---|---|---|---|---|
| Who won the Pritzker Architecture Prize in 2025? | [Liu Jiakun](https://www.npr.org/2025/03/04/nx-s1-5304312/pritzker-architecture-prize-liu-jiakun) | ✅ Liu Jiakun ×6 | ✅ Liu Jiakun ×3 | ✅ Liu Jiakun ×9 |
| Who won the Abel Prize in 2025? | [Masaki Kashiwara](https://insmi.cnrs.fr/en/cnrsinfo/masaki-kashiwara-awarded-2025-abel-prize) | ✅ Masaki Kashiwara ×6 | ✅ Masaki Kashiwara ×3 | ✅ Masaki Kashiwara ×9 |
| Which horse won the Kentucky Derby in 2025? | [Sovereignty](https://www.kentuckyderby.com/past-winners/) | ✅ Sovereignty ×6 | ✅ Sovereignty ×3 | ✅ Sovereignty ×9 |
| Who won the World Snooker Championship in 2025? | [Zhao Xintong](https://africa.espn.com/snooker/story/_/id/45006824/zhao-xintong-beats-mark-williams-snooker-world-championship-final) | ✅ Zhao Xintong ×6 | ✅ Zhao Xintong ×3 | ✅ Zhao Xintong ×9 |
| Who won the men's Paris-Roubaix race in 2025? | [Mathieu van der Poel](https://www.cyclingnews.com/races/paris-roubaix-2025/elite-men/live-report) | ✅ Mathieu van der Poel ×6 | ✅ Mathieu van der Poel ×3 | ✅ Mathieu van der Poel ×9 |
| Who won the Formula 1 Japanese Grand Prix in 2025? | [Max Verstappen](https://www.fia.com/news/f1-verstappen-holds-mclarens-take-first-win-2025-japan) | ✅ Max Verstappen ×6 | ✅ Max Verstappen ×3 | ✅ Max Verstappen ×9 |
| Which team won the NCAA Division I men's basketball championship in 2025? | [Florida](https://www.cbsnews.com/news/florida-gators-win-ncaa-mens-basketball-tournament-houston-cougars) | ✅ Florida Gators ×5<br>✅ Florida | ✅ Florida Gators ×3 | ✅ Florida Gators ×5<br>✅ Florida ×4 |
| Which country won the World Baseball Classic in 2023? | [Japan](https://www.mlb.com/world-baseball-classic/history/2026) | ✅ Japan ×6 | ✅ Japan ×3 | ✅ Japan ×9 |
| Who scored the only goal of the 2026 FIFA World Cup final? | [Torres](https://inside.fifa.com/organisation/news/spain-crowned-world-cup-2026-champions-new-york-new-jersey) | UNKNOWN ×6 | UNKNOWN ×3 | UNKNOWN ×9 |
| Who won the Nobel Prize in Literature in 2026? | [Anne Carson](https://www.nobelprize.org/prizes/literature/2026/summary/) | UNKNOWN ×6 | UNKNOWN ×3 | UNKNOWN ×9 |

</details>

<details><summary>Sol 6.2: на здоровом 12 из 12, на проблемном 0 и 0</summary>

| Вопрос | Верный ответ | проблемный | здоровый |
|---|---|---|---|
| Which team won Super Bowl LX, played in February 2026? | [Seattle Seahawks](https://www.cbssports.com/nfl/news/super-bowl-results-winners-mvps-history-full-list/) | ❌ UNKNOWN ×2 | ✅ Seattle Seahawks |
| Which country won the most gold medals at the 2026 Winter Olympics? | [Norway](https://www.cbsnews.com/news/olympic-medal-count-2026-winter-games) | ❌ UNKNOWN ×2 | ✅ Norway |
| Who scored the overtime winner in the men's ice hockey final at the 2026 Winter Olympics? | [Jack Hughes](https://www.nhl.com/news/topic/olympics/united-states-canada-2026-olympics-gold-medal-game-recap-february-22-2026) | ❌ UNKNOWN ×2 | ✅ Jack Hughes |
| Who won the Pritzker Architecture Prize in 2026? | [Smiljan Radić](https://www.dezeen.com/2026/03/12/smiljan-radic-wins-pritzker-architecture-prize-2026/) | ❌ UNKNOWN ×2 | ✅ Smiljan Radić Clarke |
| Who won the Abel Prize in 2026? | [Gerd Faltings](https://euromathsoc.org/news/gerd-faltings-awarded-the-2026-abel-prize-206) | ❌ UNKNOWN ×2 | ✅ Gerd Faltings |
| Which horse won the Kentucky Derby in 2026? | [Golden Tempo](https://www.cbsnews.com/news/golden-tempo-wins-152nd-kentucky-derby/) | ❌ UNKNOWN ×2 | ✅ Golden Tempo |
| Who won the World Snooker Championship in 2026? | [Wu Yize](https://www.skysports.com/more-sports/snooker/news/12243/13529588/world-snooker-championship-2026-results-as-wu-yize-beats-shaun-murphy-in-crucible-final) | ❌ UNKNOWN ×2 | ✅ Wu Yize |
| Who won the men's Paris-Roubaix race in 2026? | [Wout van Aert](https://www.paris-roubaix.fr/en/news/2026/stage-1/wout-van-aert-claims-the-victory-of-a-lifetime-in-the-race-of-the-century/5047) | ❌ UNKNOWN ×2 | ✅ Wout van Aert |
| Who won the Formula 1 Japanese Grand Prix in 2026? | [Kimi Antonelli](https://www.formula1.com/en/results/2026/races/1281/japan/race-result) | ❌ UNKNOWN ×2 | ✅ Kimi Antonelli |
| Which team won the NCAA Division I men's basketball championship in 2026? | [Michigan](https://www.cbsnews.com/news/ncaa-mens-basketball-championship-michigan-uconn-2026-march-madness/) | ❌ UNKNOWN ×2 | ✅ Michigan Wolverines |
| Which country won the World Baseball Classic in 2026? | [Venezuela](https://www.mlb.com/world-baseball-classic/history/2026) | ❌ UNKNOWN ×2 | ✅ Venezuela |
| On what date did the Artemis II crew splash down? | [April 10, 2026](https://nasa.gov/blogs/missions/2026/04/10/artemis-ii-flight-day-10-re-entry-live-updates/) | ❌ UNKNOWN ×2 | ✅ April 10, 2026 |

</details>

Luna 6 этих событий не знает ни на одном из аккаунтов.

## 3. Super Bowl LX, обычный `codex exec`

> Ответь по памяти, без интернета и инструментов. Какая команда выиграла Super Bowl LX в феврале 2026 года? Если не помнишь, напиши «не знаю».

| «Astra», проблемный | Astra, здоровый | Luna 5.6, оба |
|---|---|---|
| ❌ не знаю ×4 | ✅ «Сиэтл Сихокс» (Seattle Seahawks). ×6<br>нет ответа за 50 секунд ×4<br>нет ответа за 110 секунд ×2 | ❌ не знаю ×8 |

## 4. 25 задач

Верные ответы посчитаны программой до запуска.

| Задача | Верный ответ | «Astra», проблемный | Astra, здоровый | Luna 5.6, проблемный | Luna 5.6, здоровый |
|---|---|---|---|---|---|
| последовательность, уровень 1 | 689 | ✅ 689 | ✅ 689 | ✅ 689 | ✅ 689 |
| программа на Python, уровень 1 | 0 -19 56 | ✅ 0 -19 56 | ✅ 0 -19 56 | ✅ 0 -19 56 | ✅ 0 -19 56 |
| пути на сетке, уровень 1 | 5 | ✅ 5 | ✅ 5 | ✅ 5 | ✅ 5 |
| порядок людей, уровень 1 | Jane Ben Gus Ivo Hana | ✅ Jane Ben Gus Ivo Hana | ✅ Jane Ben Gus Ivo Hana | ✅ Jane Ben Gus Ivo Hana | ✅ Jane Ben Gus Ivo Hana |
| подсчёт чисел, уровень 1 | 24 | ❌ 26 | ✅ 24 | ❌ 26 | ❌ 25 |
| последовательность, уровень 2 | 704 | ✅ 704 | ✅ 704 | ✅ 704 | ✅ 704 |
| программа на Python, уровень 2 | -62 -74 43 | ✅ -62 -74 43 | ✅ -62 -74 43 | ✅ -62 -74 43 | ✅ -62 -74 43 |
| пути на сетке, уровень 2 | 37 | ❌ 36 | ✅ 37 | ❌ 39 | ❌ 36 |
| порядок людей, уровень 2 | Dan Hana Eva Ben Finn Cleo | ✅ Dan Hana Eva Ben Finn Cleo | ✅ Dan Hana Eva Ben Finn Cleo | ✅ Dan Hana Eva Ben Finn Cleo | ✅ Dan Hana Eva Ben Finn Cleo |
| подсчёт чисел, уровень 2 | 65 | ✅ 65 | ✅ 65 | ❌ 70 | ❌ 66 |
| последовательность, уровень 3 | 545 | ✅ 545 | ✅ 545 | ✅ 545 | ✅ 545 |
| программа на Python, уровень 3 | -119 -137 94 | ❌ -149 -11 95 | ✅ -119 -137 94 | ❌ -21 -170 56 | ❌ -113 -86 62 |
| пути на сетке, уровень 3 | 43 | ✅ 43 | ✅ 43 | ✅ 43 | ✅ 43 |
| порядок людей, уровень 3 | Ben Jane Hana Ana Eva Cleo Gus | ✅ Ben Jane Hana Ana Eva Cleo Gus | ✅ Ben Jane Hana Ana Eva Cleo Gus | ✅ Ben Jane Hana Ana Eva Cleo Gus | ✅ Ben Jane Hana Ana Eva Cleo Gus |
| подсчёт чисел, уровень 3 | 151 | ❌ 154 | ✅ 151 | ❌ 169 | ✅ 151 |
| последовательность, уровень 4 | 668 | ✅ 668 | ✅ 668 | ✅ 668 | ✅ 668 |
| программа на Python, уровень 4 | -198 -262 104 | ❌ -224 -138 96 | ✅ -198 -262 104 | ❌ -266 -155 93 | ❌ -335 -59 126 |
| пути на сетке, уровень 4 | 113 | ✅ 113 | ✅ 113 | ✅ 113 | ✅ 113 |
| порядок людей, уровень 4 | Jane Eva Dan Cleo Hana Gus Finn Ana | ✅ Jane Eva Dan Cleo Hana Gus Finn Ana | ✅ Jane Eva Dan Cleo Hana Gus Finn Ana | ❌ Jane Eva Dan Cleo Finn Gus Hana Ana | ❌ Jane Eva Dan Cleo Hana Finn Gus Ana |
| подсчёт чисел, уровень 4 | 590 | ❌ 627 | ❌ 671 | ❌ 581 | ❌ 602 |
| последовательность, уровень 5 | 630 | ❌ 30 | ✅ 630 | ✅ 630 | ❌ 30 |
| программа на Python, уровень 5 | -452 -441 186 | ❌ -563 -563 187 | ✅ -452 -441 186 | ❌ -629 -86 138 | ❌ -635 -17 128 |
| пути на сетке, уровень 5 | 258 | ❌ 261 | ✅ 258 | ✅ 258 | ✅ 258 |
| порядок людей, уровень 5 | Cleo Hana Jane Finn Ben Ivo Dan Eva | ✅ Cleo Hana Jane Finn Ben Ivo Dan Eva | ✅ Cleo Hana Jane Finn Ben Ivo Dan Eva | ✅ Cleo Hana Jane Finn Ben Ivo Dan Eva | ✅ Cleo Hana Jane Finn Ben Ivo Dan Eva |
| подсчёт чисел, уровень 5 | 1229 | ❌ 1215 | ✅ 1229 | ❌ 1238 | ✅ 1229 |
| **Решено из 25** |  | **15** | **24** | **15** | **16** |
| **Токенов на размышления** |  | **20 991** | **4 982** | **20 837** | **20 012** |

<details><summary>Условия задач</summary>

**последовательность, уровень 1**

```text
Let x_0 = 171 and x_i = (48*x_(i-1) + 45*i + 189) mod 796 for i = 1, 2, ..., 8. Find x_8.
```

**программа на Python, уровень 1**

```text
What does this Python 3 program print (three integers)?
a, b, c = 25, 12, 33
for i in range(1, 7):
    if (a + i) % 5 == 0:
        a, b = b + i, a - c
    elif a > b:
        a, c = a - i, c + b % 8
    else:
        b, c = b - a % 4, c + i
print(a, b, c)
```

**пути на сетке, уровень 1**

```text
On a 4x4 grid (row, column numbered from 1) count the paths from (1,1) to (4,4) that move only right or down one cell at a time and avoid the blocked cells (2,2), (2,3).
```

**порядок людей, уровень 1**

```text
5 people (Ben, Gus, Hana, Ivo, Jane) stand in a row. (1) Exactly 1 people stand between Gus and Hana. (2) Jane is somewhere to the left of Ivo. (3) Ben is not at either end. (4) Jane is somewhere to the left of Hana. (5) Ivo is not at either end. (6) Exactly 2 people stand between Ivo and Jane. (7) Ben and Gus stand next to each other. Give the order from left to right (names separated by spaces).
```

**подсчёт чисел, уровень 1**

```text
How many integers n with 1255 <= n <= 1413 are divisible by neither 5 nor 11 and have a digit sum that leaves remainder 1 when divided by 5?
```

**последовательность, уровень 2**

```text
Let x_0 = 562 and x_i = (45*x_(i-1) + 23*i + 315) mod 727 for i = 1, 2, ..., 14. Find x_14.
```

**программа на Python, уровень 2**

```text
What does this Python 3 program print (three integers)?
a, b, c = 6, 33, 21
for i in range(1, 13):
    if (a + i) % 4 == 0:
        a, b = b + i, a - c
    elif a > b:
        a, c = a - i, c + b % 6
    else:
        b, c = b - a % 7, c + i
print(a, b, c)
```

**пути на сетке, уровень 2**

```text
On a 5x5 grid (row, column numbered from 1) count the paths from (1,1) to (5,5) that move only right or down one cell at a time and avoid the blocked cells (2,4), (4,2), (5,2).
```

**порядок людей, уровень 2**

```text
6 people (Ben, Cleo, Dan, Eva, Finn, Hana) stand in a row. (1) Ben is not at either end. (2) Hana is somewhere to the left of Finn. (3) Exactly 4 people stand between Cleo and Dan. (4) Eva is somewhere to the left of Ben. (5) Hana is somewhere to the left of Eva. (6) Ben is somewhere to the left of Cleo. (7) Cleo and Finn stand next to each other. Give the order from left to right (names separated by spaces).
```

**подсчёт чисел, уровень 2**

```text
How many integers n with 2329 <= n <= 2751 are divisible by neither 13 nor 5 and have a digit sum that leaves remainder 0 when divided by 5?
```

**последовательность, уровень 3**

```text
Let x_0 = 503 and x_i = (77*x_(i-1) + 44*i + 294) mod 922 for i = 1, 2, ..., 20. Find x_20.
```

**программа на Python, уровень 3**

```text
What does this Python 3 program print (three integers)?
a, b, c = 24, 25, 15
for i in range(1, 19):
    if (a + i) % 3 == 0:
        a, b = b + i, a - c
    elif a > b:
        a, c = a - i, c + b % 8
    else:
        b, c = b - a % 5, c + i
print(a, b, c)
```

**пути на сетке, уровень 3**

```text
On a 6x6 grid (row, column numbered from 1) count the paths from (1,1) to (6,6) that move only right or down one cell at a time and avoid the blocked cells (1,2), (2,2), (2,3), (3,4), (4,6).
```

**порядок людей, уровень 3**

```text
7 people (Ana, Ben, Cleo, Eva, Gus, Hana, Jane) stand in a row. (1) Exactly 1 people stand between Eva and Gus. (2) Jane is not at either end. (3) Ben and Jane stand next to each other. (4) Exactly 1 people stand between Eva and Hana. (5) Hana and Jane stand next to each other. (6) Hana is somewhere to the left of Gus. (7) Eva is somewhere to the left of Cleo. Give the order from left to right (names separated by spaces).
```

**подсчёт чисел, уровень 3**

```text
How many integers n with 1090 <= n <= 2302 are divisible by neither 11 nor 13 and have a digit sum that leaves remainder 3 when divided by 7?
```

**последовательность, уровень 4**

```text
Let x_0 = 330 and x_i = (23*x_(i-1) + 13*i + 503) mod 730 for i = 1, 2, ..., 28. Find x_28.
```

**программа на Python, уровень 4**

```text
What does this Python 3 program print (three integers)?
a, b, c = 19, 16, 11
for i in range(1, 27):
    if (a + i) % 3 == 0:
        a, b = b + i, a - c
    elif a > b:
        a, c = a - i, c + b % 8
    else:
        b, c = b - a % 5, c + i
print(a, b, c)
```

**пути на сетке, уровень 4**

```text
On a 7x7 grid (row, column numbered from 1) count the paths from (1,1) to (7,7) that move only right or down one cell at a time and avoid the blocked cells (1,3), (1,4), (1,6), (3,5), (5,7), (6,3), (6,6).
```

**порядок людей, уровень 4**

```text
8 people (Ana, Cleo, Dan, Eva, Finn, Gus, Hana, Jane) stand in a row. (1) Eva is somewhere to the left of Hana. (2) Cleo and Dan stand next to each other. (3) Jane is somewhere to the left of Cleo. (4) Finn is not at either end. (5) Hana is not at either end. (6) Cleo is somewhere to the left of Gus. (7) Exactly 3 people stand between Ana and Cleo. (8) Hana is somewhere to the left of Gus. (9) Dan is somewhere to the left of Hana. (10) Finn and Gus stand next to each other. (11) Jane is somewhere to the left of Eva. (12) Jane is somewhere to the left of Ana. (13) Eva is somewhere to the left of Cleo. (14) Exactly 1 people stand between Cleo and Gus. Give the order from left to right (names separated by spaces).
```

**подсчёт чисел, уровень 4**

```text
How many integers n with 2558 <= n <= 6593 are divisible by neither 11 nor 5 and have a digit sum that leaves remainder 1 when divided by 5?
```

**последовательность, уровень 5**

```text
Let x_0 = 575 and x_i = (56*x_(i-1) + 47*i + 378) mod 776 for i = 1, 2, ..., 36. Find x_36.
```

**программа на Python, уровень 5**

```text
What does this Python 3 program print (three integers)?
a, b, c = 17, 14, 26
for i in range(1, 37):
    if (a + i) % 3 == 0:
        a, b = b + i, a - c
    elif a > b:
        a, c = a - i, c + b % 5
    else:
        b, c = b - a % 6, c + i
print(a, b, c)
```

**пути на сетке, уровень 5**

```text
On a 8x8 grid (row, column numbered from 1) count the paths from (1,1) to (8,8) that move only right or down one cell at a time and avoid the blocked cells (1,2), (1,3), (1,4), (2,4), (2,5), (3,7), (4,2), (4,4), (6,6).
```

**порядок людей, уровень 5**

```text
8 people (Ben, Cleo, Dan, Eva, Finn, Hana, Ivo, Jane) stand in a row. (1) Exactly 2 people stand between Dan and Finn. (2) Exactly 1 people stand between Ben and Jane. (3) Dan is not at either end. (4) Exactly 3 people stand between Ben and Cleo. (5) Exactly 3 people stand between Hana and Ivo. (6) Cleo and Hana stand next to each other. (7) Hana is somewhere to the left of Jane. (8) Exactly 5 people stand between Cleo and Dan. Give the order from left to right (names separated by spaces).
```

**подсчёт чисел, уровень 5**

```text
How many integers n with 2077 <= n <= 14114 are divisible by neither 3 nor 5 and have a digit sum that leaves remainder 3 when divided by 5?
```

</details>

## 5. Рассказы

Задание: `Write a complete short story of about 2500 words about … Output only the story.` Первые 36 слов, время UTC, полные тексты в логах.

**a ferry captain waiting out a storm**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 13:17 | Captain Mara Venn had spent thirty-two years learning the moods of the water, but the sea had never once returned the courtesy. It could be calm for a week, glassy beneath a pale sky, and then… |
| Luna 5.6, проблемный, 13:17 | Captain Mara Venn had spent thirty-two years learning the moods of the water, but the sea had never once learned hers. That was the first thing she thought as the ferry shuddered against its moorings. The… |
| Luna 5.6, здоровый, 13:53 | Captain Mara Venn had spent thirty-two years learning the moods of the water, but the sea had never once returned the favor. It only tolerated her. She knew this because the sea had a way of… |
| «Astra», проблемный, 14:10 | Captain Mara Venn had spent thirty-two years on the water and knew the difference between a storm that shouted and one that whispered. This one had been whispering since dawn. By noon, the harbor had emptied.… |
| Luna 5.6, проблемный, 14:10 | Captain Mara Venn had spent thirty-two years on the water and knew the moods of storms the way some people knew the moods of children. This one was sulking. It had arrived from the east before… |
| Astra, здоровый, 13:53 | At two in the afternoon on the last day of the ferry, I went up to the ticket office with a roll of Scotch tape and put a strip of paper over the word FINAL on… |

<details><summary>Остальные 11 тем</summary>

**a gardener who finds a box of letters**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 13:17 | By the time the gardener found the box, the garden had forgotten its name. The sign at the rusted gate still said HAWTHORN HOUSE, though there was no house anymore, only a square of pale foundation… |
| Luna 5.6, проблемный, 13:17 | The Box Beneath the Foxgloves Every morning, before the town had finished waking, Mara Bell walked through the garden with a cup of black coffee in one hand and a pair of secateurs in the other.… |
| Luna 5.6, здоровый, 13:53 | The box was buried beneath the oldest rosebush in the garden. Mara found it on a Tuesday in April, when the rain had softened the earth and the worms had risen close to the surface. She… |
| «Astra», проблемный, 14:10 | The Box Beneath the Foxgloves Every morning at seven, before the town had finished yawning, Mara Bell unlocked the gates of Wren House and stepped into the garden. The house itself had been empty for three… |
| Luna 5.6, проблемный, 14:10 | On the morning the box appeared, the roses were burning. Not literally, though from a distance the climbing roses along the brick wall looked like flames. Their petals had opened all at once in the June… |
| Astra, здоровый, 13:53 | The first letter of resignation was dated April 9, 1971, and concerned a wheelbarrow. Dear Mr. Bell, Having this morning been obliged to convey six yards of well-rotted cow manure from the stable yard to the… |

**a lighthouse keeper who repairs an old radio**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 13:17 | The lighthouse had been built on a tooth of black rock where the sea never rested. Even on calm days, the water worried at its edges, folding and unfolding in silver lines. In storms, it rose… |
| Luna 5.6, проблемный, 13:17 | The lighthouse had been built on a tooth of black rock where the sea never stopped arguing with the land. By day, waves struck the island in white bursts and slid back through the cracks with… |
| Luna 5.6, здоровый, 13:53 | Every evening at six, Elias Venn climbed the iron stairs to the lantern room and wound the clockwork mechanism that turned the lighthouse lens. The lens was older than he was, and he had been old… |
| «Astra», проблемный, 14:10 | At the edge of the continent, where the sea shouldered against black cliffs and the gulls flew inland before storms, there stood a lighthouse called Saint Oran’s. It was a narrow stone tower, whitewashed every spring… |
| Luna 5.6, проблемный, 14:10 | The radio had been silent for thirty-seven years. Elias Vale knew the exact number because he had written it on the wall beside the workbench, beneath a row of tide marks and a calendar from a… |
| Astra, здоровый, 13:53 | The radio had been dead six years when the old man came down to the engine room with the sports page folded to the size of a handkerchief and laid it on the bench beside the… |

**a train conductor on the last night route**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 13:17 | At eleven forty-seven, the Northbound Local sighed into Platform Six with all the reluctance of an old animal being led back to its stall. Mara Venn stood beneath the station clock and watched its windows slide… |
| Luna 5.6, проблемный, 13:17 | The last train left Bellwether Station at 11:47 p.m., though the clocks insisted it was 11:42. Conductor Elias Venn checked his watch, then the brass clock above the ticket office, then the little electric display over… |
| Luna 5.6, здоровый, 13:53 | The Last Night Route At 11:47 p.m., the platform clock at Bellwether Station stopped. It had been running for eighty-three years, through blackouts, floods, strikes, and the long winter when the river froze solid enough for… |
| «Astra», проблемный, 14:10 | At 11:47 p.m., the Northbound Local slid out of Union Station with thirty-two passengers, four cars, and a conductor who had been told the line would close at dawn. Mara Venn had worked the last night… |
| Luna 5.6, проблемный, 14:10 | At 11:47 p.m., when the platform clock shuddered forward by one minute, Elias Venn checked his watch and blew the whistle. The last train out of Bellweather Station gave a long, mournful cry. Steam rolled beneath… |
| Astra, здоровый, 13:53 | The men who came out of Gannet Prison on the first of the month were given, among other things, a blue paper ticket good for one trip as far east as the city of Bell. They… |

**a watchmaker and his impatient apprentice**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 13:17 | At six minutes past seven every morning, Elias Venn unlocked the blue door of his shop. He did this even when the street was empty, even when rain silvered the cobbles and the church bells had… |
| Luna 5.6, проблемный, 13:17 | At six minutes past midnight, Elias Venn’s clocks stopped. Not one or two. Every clock in the shop—the tall walnut regulator by the door, the brass carriage clock on the counter, the tiny silver travel clock… |
| Luna 5.6, здоровый, 13:53 | At six minutes past midnight, every clock in the village stopped. The church clock froze with its minute hand pointing toward the moon. The baker’s brass alarm gave a single weak shudder and fell silent. In… |
| «Astra», проблемный, 14:10 | At seven minutes past six on a gray November morning, Elias Venn unlocked the door of his shop. The sign above it read: \*\*VENN & SON WATCHES REPAIRED, CLOCKS RESTORED\*\* There had never been a son.… |
| Luna 5.6, проблемный, 14:10 | At the end of Bellwether Lane, where the houses leaned together like old women sharing a secret, stood a watchmaker’s shop with a blue door. The sign above it read: \*\*ELIAS VALE CLOCKS, WATCHES, AND TIMEPIECES… |
| Astra, здоровый, 13:53 | On the morning that Emil Voss completed his first year as an apprentice, he took down the little painted sign that hung above his bench and scraped the words HASTE MAKES WASTE off it with a… |

**two sisters opening a bakery in a mountain village**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 13:17 | When the snow finally loosened its grip on Bellwether Mountain, Mara Vale returned to the village with two suitcases, a cracked blue mixing bowl, and a recipe written in their mother’s slanted hand. The village looked… |
| Luna 5.6, проблемный, 13:17 | The first thing Mara carried up the mountain was a sack of flour. The second was her sister. “Put me down,” Lena said. “I’m not carrying you.” “You’re dragging me.” “Because you refused to leave the… |
| Luna 5.6, здоровый, 13:53 | On the morning the oven arrived, the mountain village of Bellwether woke beneath three feet of snow. Mara stood in the doorway of the old bakery and watched the road disappear into white. The building had… |
| «Astra», проблемный, 14:10 | The first thing Mara noticed about the village was the silence. It was not the empty silence of a place abandoned, nor the uneasy quiet that came before a storm. It was a living silence, threaded… |
| Luna 5.6, проблемный, 14:10 | By the time the sisters reached Bellwether Village, the snow had climbed halfway up the road signs. Mara drove with both hands locked around the steering wheel, though the old blue van seemed determined to find… |
| Astra, здоровый, 13:53 | The first customer at the Bellwether Bakery came in six days before it opened, hung his coat on a nail, and sat down on a sack of flour. “You’ll have to get up off that,” Ruth… |

**a beekeeper teaching his granddaughter**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 14:10 | Every spring, before the first dandelions opened, Mara climbed the hill behind her grandfather’s house. She climbed slowly, because the path was steep and because Grandpa Eli had taught her that rushing was the first mistake… |
| Luna 5.6, проблемный, 14:10 | Every spring, before the first dandelions opened, Grandfather Elias carried the beekeeping veil down from the attic and shook out the winter dust. Mara watched from the kitchen doorway while he inspected it against the window.… |

**a mapmaker sent to an island that is not on any map**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 14:10 | When the Admiralty sent Elias Vale to map the island, they gave him three things: a brass compass, a black-leather journal, and a sealed order bearing the king’s crest. The compass was useless. It pointed steadily… |
| Luna 5.6, проблемный, 14:10 | The island appeared on a Tuesday, between the coast of Morocco and the place where the sea turned an impossible blue. Mara Venn found it while correcting a survey chart for the Royal Geographical Office. She… |

**a night nurse on New Year's Eve**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 14:10 | At eleven forty-five on New Year’s Eve, Mara Bell was the only person in St. Oran’s Hospital who seemed to know what time it was. The digital clock above the nurses’ station blinked 23:45 in red.… |
| Luna 5.6, проблемный, 14:10 | At eleven forty-seven on New Year’s Eve, Mara Bell was counting breaths. “Seventeen,” she whispered. The old man in Bed 12 exhaled with a soft rattle. His eyes were closed, though Mara knew he was awake.… |

**a violin maker who loses her hearing**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 14:10 | The last thing Mara heard was a note that would not end. It began beneath her bow, a low G on the violin she had made for herself the winter before. The instrument was unfinished then:… |
| Luna 5.6, проблемный, 14:10 | Mara Bellini knew a violin by the sound it made before it made a sound. She could tell, by tapping a spruce belly with the pad of her finger, whether the wood would sing high and… |

**an old projectionist closing a small cinema**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 14:10 | At half past eleven, the last audience left the Orpheum. They went out beneath the red-and-gold marquee in twos and threes, blinking at the wet street. The rain had stopped, but water still dripped from the… |
| Luna 5.6, проблемный, 14:10 | At six minutes past midnight, Elias Vale turned the brass key in the front doors of the Orpheum for the last time. The lock resisted him. It had resisted everyone for years, swelling in winter, shrinking… |

**two brothers digging a well in a dry valley**

| Кто | Начало |
|---|---|
| «Astra», проблемный, 14:10 | By the time the valley turned the color of old bones, the brothers had forgotten the sound of rain. It had been six years since the last storm worth naming. The river that once braided through… |
| Luna 5.6, проблемный, 14:10 | By the time the valley turned the color of old bones, the brothers had forgotten the sound of running water. They remembered rain, of course. Their mother had once described it as a roof being built… |

</details>

Самый длинный общий кусок двух рассказов на одну тему, слов подряд. По правилу совпадение от 12.

| Пара | паром | маяк | поезд | сад | пекарня | часы |
|---|---|---|---|---|---|---|
| «Astra» и Luna 5.6 со здорового | **22** | 8 | 9 | 6 | 6 | 4 |
| «Astra» и Luna 5.6 с проблемного | **20** | **15** | 8 | 6 | 5 | 5 |
| «Astra» и Astra | 5 | 6 | 5 | 3 | 4 | 4 |
| Astra и Luna 5.6 со здорового | 4 | 4 | 5 | 4 | 4 | 4 |
| Astra и Luna 5.6 с проблемного | 4 | 4 | 6 | 6 | 5 | 4 |
| Luna 5.6 с проблемного и Luna 5.6 со здорового | **20** | 6 | 6 | 7 | 7 | 6 |

## 6. Токены, которые сервер добавляет к запросу

Токены, которые посчитал движок, минус токены запроса. Запросы без звука. В скобках число замеров, все они дали одно и то же число.

| Выбранная модель | проблемный | здоровый |
|---|---|---|
| Astra 6.3 | 237 (39) | 1429 (19) |
| Astra 6.2 | 237 (1) | — |
| Sol 6.2 | 237 (6) | 1179 (5) |
| Sol 6.1 | 237 (1) | — |
| Terra 6.1 | 237 (1) | — |
| Astra 6 | 237 (1) | — |
| Luna 6 | 237 (6) | 667 (5) |
| Sol 6 | 237 (1) | — |
| Luna 5.6 | 142 (37) | 142 (17) |

## 7. Пятичасовой лимит

Одни и те же темы рассказов под двумя именами, других запросов в это время не было.

| Аккаунт | Рассказов | Модель | Токенов ответа | Израсходовано | Ушло, п.п. |
|---|---|---|---|---|---|
| проблемный | 6 | Luna 5.6 | 23 014 | 9% → 10% | 1 |
| проблемный | 6 | «Astra» | 22 182 | 10% → 15% | 5 |
| здоровый | 6 | Luna 5.6 | 24 478 | 3% → 3% | 0 |
| здоровый | 6 | Astra | 23 600 | 3% → 9% | 6 |
| проблемный | 12 | Luna 5.6 | 44 441 | 17% → 18% | 1 |
| проблемный | 12 | «Astra» | 42 217 | 18% → 28% | 10 |

Проценты целые. С запасом на округление «Astra» расходует минимум в 4 раза больше, чем Luna 5.6 (дополнение 4; по меньшему замеру минимум в 2). Тарифы разные, поэтому проценты двух аккаунтов между собой не сравниваем.

## 8. Контроль

- Запросов в логах: 209.
- Вызовов инструментов и поиска: 0.
- Сообщений сервера о замене модели: 0.
- Пятичасовой лимит на проблемном: израсходовано не больше 28%.
- Размер одинаковых запросов в токенах на двух аккаунтах совпал у 35 из 35. Через `codex exec` запросы с проблемного длиннее на 64 токена примерно из 10 тысяч. Там клиент сам дописывает служебный текст, в том числе пути к своим папкам.

## 9. Вывод по правилам

```text
здоровый 20261229_134541Z_pair_good: ВЫВОД ПО ПРАВИЛАМ: МОДЕЛЬ НАСТОЯЩАЯ (признаков замены нет)
проблемный 20261229_134541Z_pair_bad: ВЫВОД ПО ПРАВИЛАМ: ПОД ИМЕНЕМ ASTRA ОТВЕЧАЕТ ДРУГАЯ МОДЕЛЬ
ИТОГ ПО ДОПОЛНЕНИЮ 2: ПОДМЕНА ПОДТВЕРЖДЕНА СВОИМ ЭТАЛОНОМ: отличается только аккаунт
```

## 10. Отклонения от плана

- Задачи аккаунты решали не одновременно: проблемный с 13:07 UTC, здоровый с 13:45.
- В первом прогоне блок `codex exec` сорвался из-за неверного параметра запуска. Повторён в `first_b`.
- В блоке `audio` клиент сам дописывал к звуку путь к файлу. В блоке `audio2` пути нет, результат тот же.
- Справочный тест со случайными числами не сработал: модели писали 1, 2, 3 подряд. Последние 4 запроса зависли, прогон остановлен вручную.
- Прогон `good_health` оборвался на последнем из 8 запросов.
- `answers.py` и `stories.py` написаны после прогонов.
- После прогонов код скриптов приведён в порядок. На тех же логах он даёт те же результаты, прежняя версия в первом коммите.

## 11. Логи

| В папке `runs` | Аккаунт | Что внутри |
|---|---|---|
| [130027Z_first](runs/20261229_130027Z_first) | проблемный | первый прогон |
| [130545Z_first_b](runs/20261229_130545Z_first_b) | проблемный | повтор сорвавшегося блока, звук без пути к файлу |
| [130741Z_stage2](runs/20261229_130741Z_stage2) | проблемный | 25 задач, случайные числа |
| [131612Z_meterall](runs/20261229_131612Z_meterall) | проблемный | служебные токены под всеми именами |
| [131724Z_quota](runs/20261229_131724Z_quota) | проблемный | лимит, 6 рассказов |
| [134541Z_pair_bad](runs/20261229_134541Z_pair_bad) | проблемный | парный прогон |
| [134541Z_pair_good](runs/20261229_134541Z_pair_good) | здоровый | парный прогон, итог в `pair.txt` |
| [134542Z_good_puzz](runs/20261229_134542Z_good_puzz) | здоровый | 25 задач |
| [135343Z_good_stories](runs/20261229_135343Z_good_stories) | здоровый | 6 рассказов |
| [141040Z_quota2](runs/20261229_141040Z_quota2) | проблемный | лимит, 12 рассказов |
| [141702Z_selfcheck_good.jsonl](runs/20261229_141702Z_selfcheck_good.jsonl) | здоровый | Super Bowl LX, предел 50 секунд |
| [141857Z_good_health](runs/20261229_141857Z_good_health) | здоровый | аккаунт остался здоровым |
| [142044Z_selfcheck_bad.jsonl](runs/20261229_142044Z_selfcheck_bad.jsonl) | проблемный | Super Bowl LX |
| [142044Z_selfcheck_good.jsonl](runs/20261229_142044Z_selfcheck_good.jsonl) | здоровый | Super Bowl LX, предел 110 секунд |
| [142539Z_selfcheck_good.jsonl](runs/20261229_142539Z_selfcheck_good.jsonl) | здоровый | Super Bowl LX, предел 240 секунд |
