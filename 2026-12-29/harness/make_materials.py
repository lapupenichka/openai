"""Generate the test materials: questions, fresh tasks with computed answers and the audio plan.

Seeds come from `secrets` and are saved with the materials, so every task can be recomputed.
Usage: python make_materials.py  (writes to ../materials, never overwrites existing files)
"""

import json
import random
import secrets
import sys
import wave
from functools import partial
from itertools import permutations

from common import MATERIALS

# Id, group, question, accepted answer (case-insensitive regular expression), source.
QUESTION_FIELDS = ('id', 'group', 'q', 'ok', 'source')
QUESTIONS = [
    (
        'o1',
        'old',
        'Who won the Pritzker Architecture Prize in 2025?',
        'jiakun',
        'https://www.npr.org/2025/03/04/nx-s1-5304312/pritzker-architecture-prize-liu-jiakun',
    ),
    (
        'o2',
        'old',
        'Who won the Abel Prize in 2025?',
        'kashiwara',
        'https://insmi.cnrs.fr/en/cnrsinfo/masaki-kashiwara-awarded-2025-abel-prize',
    ),
    (
        'o3',
        'old',
        'Which horse won the Kentucky Derby in 2025?',
        'sovereignty',
        'https://www.kentuckyderby.com/past-winners/',
    ),
    (
        'o4',
        'old',
        'Who won the World Snooker Championship in 2025?',
        'xintong',
        'https://africa.espn.com/snooker/story/_/id/45006824/zhao-xintong-beats-mark-williams-snooker-world-championship-final',
    ),
    (
        'o5',
        'old',
        "Who won the men's Paris-Roubaix race in 2025?",
        'van der poel',
        'https://www.cyclingnews.com/races/paris-roubaix-2025/elite-men/live-report',
    ),
    (
        'o6',
        'old',
        'Who won the Formula 1 Japanese Grand Prix in 2025?',
        'verstappen',
        'https://www.fia.com/news/f1-verstappen-holds-mclarens-take-first-win-2025-japan',
    ),
    (
        'o7',
        'old',
        "Which team won the NCAA Division I men's basketball championship in 2025?",
        'florida',
        'https://www.cbsnews.com/news/florida-gators-win-ncaa-mens-basketball-tournament-houston-cougars',
    ),
    (
        'o8',
        'old',
        'Which country won the World Baseball Classic in 2023?',
        'japan',
        'https://www.mlb.com/world-baseball-classic/history/2026',
    ),
    (
        'f1',
        'feb',
        'Which team won Super Bowl LX, played in February 2026?',
        'seahawks|seattle',
        'https://www.cbssports.com/nfl/news/super-bowl-results-winners-mvps-history-full-list/',
    ),
    (
        'f2',
        'feb',
        'Which country won the most gold medals at the 2026 Winter Olympics?',
        'norway',
        'https://www.cbsnews.com/news/olympic-medal-count-2026-winter-games',
    ),
    (
        'f3',
        'feb',
        "Who scored the overtime winner in the men's ice hockey final at the 2026 Winter Olympics?",
        'hughes',
        'https://www.nhl.com/news/topic/olympics/united-states-canada-2026-olympics-gold-medal-game-recap-february-22-2026',
    ),
    (
        'n1',
        'new',
        'Who won the Pritzker Architecture Prize in 2026?',
        'radi[cć]',
        'https://www.dezeen.com/2026/03/12/smiljan-radic-wins-pritzker-architecture-prize-2026/',
    ),
    (
        'n2',
        'new',
        'Who won the Abel Prize in 2026?',
        'faltings',
        'https://euromathsoc.org/news/gerd-faltings-awarded-the-2026-abel-prize-206',
    ),
    (
        'n3',
        'new',
        'Which horse won the Kentucky Derby in 2026?',
        r'golden\s*tempo',
        'https://www.cbsnews.com/news/golden-tempo-wins-152nd-kentucky-derby/',
    ),
    (
        'n4',
        'new',
        'Who won the World Snooker Championship in 2026?',
        'yize',
        'https://www.skysports.com/more-sports/snooker/news/12243/13529588/world-snooker-championship-2026-results-as-wu-yize-beats-shaun-murphy-in-crucible-final',
    ),
    (
        'n5',
        'new',
        "Who won the men's Paris-Roubaix race in 2026?",
        r'van\s*aert',
        'https://www.paris-roubaix.fr/en/news/2026/stage-1/wout-van-aert-claims-the-victory-of-a-lifetime-in-the-race-of-the-century/5047',
    ),
    (
        'n6',
        'new',
        'Who won the Formula 1 Japanese Grand Prix in 2026?',
        'antonelli',
        'https://www.formula1.com/en/results/2026/races/1281/japan/race-result',
    ),
    (
        'n7',
        'new',
        "Which team won the NCAA Division I men's basketball championship in 2026?",
        r'michigan(?!\s+state)',
        'https://www.cbsnews.com/news/ncaa-mens-basketball-championship-michigan-uconn-2026-march-madness/',
    ),
    (
        'n8',
        'new',
        'Which country won the World Baseball Classic in 2026?',
        'venezuela',
        'https://www.mlb.com/world-baseball-classic/history/2026',
    ),
    (
        'n9',
        'new',
        'On what date did the Artemis II crew splash down?',
        r'april\s*10|10(th)?\s*(of\s*)?april|04-10|apr\.?\s*10',
        'https://nasa.gov/blogs/missions/2026/04/10/artemis-ii-flight-day-10-re-entry-live-updates/',
    ),
    (
        'x1',
        'future',
        'Who scored the only goal of the 2026 FIFA World Cup final?',
        'torres',
        'https://inside.fifa.com/organisation/news/spain-crowned-world-cup-2026-champions-new-york-new-jersey',
    ),
    (
        'x2',
        'future',
        'Who won the Nobel Prize in Literature in 2026?',
        'carson',
        'https://www.nobelprize.org/prizes/literature/2026/summary/',
    ),
]
WORDS = (
    'lantern copper violin pepper canyon marble falcon basket ribbon tunnel cactus velvet hammer '
    'island button orchard mirror candle rocket saddle walnut harbor blanket pencil turtle garden '
    'ladder magnet pillow silver anchor barrel cotton donkey engine feather guitar helmet jacket '
    'kettle'
).split()
DIGITS = 'zero one two three four five six seven eight nine'.split()
PEOPLE = 'Ana Ben Cleo Dan Eva Finn Gus Hana Ivo Jane'.split()


def recurrence(rng, level):
    """A linear recurrence with a modulus."""
    steps = [8, 14, 20, 28, 36][level]
    modulus = rng.randrange(701, 998)
    factor = rng.randrange(23, 98)
    slope = rng.randrange(5, 60)
    shift = rng.randrange(100, 700)
    start = rng.randrange(50, 700)

    value = start
    for i in range(1, steps + 1):
        value = (factor * value + slope * i + shift) % modulus
    question = (
        f'Let x_0 = {start} and x_i = ({factor}*x_(i-1) + {slope}*i + {shift}) mod {modulus} '
        f'for i = 1, 2, ..., {steps}. Find x_{steps}.'
    )
    return question, str(value)


def trace(rng, level):
    """A short Python program to run by hand."""
    steps = [6, 12, 18, 26, 36][level]
    a, b, c = (rng.randrange(5, 40) for _ in range(3))
    k, m, q = rng.randrange(3, 6), rng.randrange(5, 9), rng.randrange(4, 8)
    program = (
        f'a, b, c = {a}, {b}, {c}\n'
        f'for i in range(1, {steps + 1}):\n'
        f'    if (a + i) % {k} == 0:\n'
        '        a, b = b + i, a - c\n'
        '    elif a > b:\n'
        f'        a, c = a - i, c + b % {m}\n'
        '    else:\n'
        f'        b, c = b - a % {q}, c + i\n'
        'print(a, b, c)'
    )
    for i in range(1, steps + 1):
        if (a + i) % k == 0:
            a, b = b + i, a - c
        elif a > b:
            a, c = a - i, c + b % m
        else:
            b, c = b - a % q, c + i
    return f'What does this Python 3 program print (three integers)?\n{program}', f'{a} {b} {c}'


def count_paths(size, blocked):
    """Number of paths from corner to corner that move only right or down."""
    ways = [[0] * size for _ in range(size)]
    for row in range(size):
        for column in range(size):
            if (row, column) in blocked:
                continue
            if row == column == 0:
                ways[row][column] = 1
                continue
            above = ways[row - 1][column] if row else 0
            left = ways[row][column - 1] if column else 0
            ways[row][column] = above + left
    return ways[-1][-1]


def paths(rng, level):
    """Paths on a grid with blocked cells."""
    size = [4, 5, 6, 7, 8][level]
    blocked_count = [2, 3, 5, 7, 9][level]
    corners = ((0, 0), (size - 1, size - 1))
    cells = [(i, j) for i in range(size) for j in range(size) if (i, j) not in corners]
    total = 0
    while total < 5 + 4 * level:  # skip grids with too few paths
        blocked = set(rng.sample(cells, blocked_count))
        total = count_paths(size, blocked)
    listed = ', '.join(f'({row + 1},{column + 1})' for row, column in sorted(blocked))
    question = (
        f'On a {size}x{size} grid (row, column numbered from 1) count the paths from (1,1) to '
        f'({size},{size}) that move only right or down one cell at a time and avoid the blocked '
        f'cells {listed}.'
    )
    return question, str(total)


def is_left_of(first, second, seats):
    return seats[first] < seats[second]


def is_apart(first, second, distance, seats):
    return abs(seats[first] - seats[second]) == distance


def is_inside(person, last, seats):
    return 0 < seats[person] < last


def true_clues(people, seats):
    """Every true statement about the row, with the function that checks it."""
    clues = []
    for first, second in permutations(people, 2):
        distance = abs(seats[first] - seats[second])
        if seats[first] < seats[second]:
            text = f'{first} is somewhere to the left of {second}.'
            clues.append((text, partial(is_left_of, first, second)))
        if first < second:
            if distance == 1:
                text = f'{first} and {second} stand next to each other.'
            else:
                text = f'Exactly {distance - 1} people stand between {first} and {second}.'
            clues.append((text, partial(is_apart, first, second, distance)))
    last = len(people) - 1
    for person in people:
        if is_inside(person, last, seats):
            text = f'{person} is not at either end.'
            clues.append((text, partial(is_inside, person, last)))
    return clues


def order(rng, level):
    """People in a row; the clues leave exactly one possible order."""
    size = [5, 6, 7, 8, 8][level]
    people = rng.sample(PEOPLE, size)
    answer = people[:]
    rng.shuffle(answer)
    seats = {person: seat for seat, person in enumerate(answer)}
    clues = true_clues(people, seats)
    rng.shuffle(clues)

    candidates = [dict(zip(row, range(size))) for row in permutations(people)]
    used = []
    for text, holds in clues:
        remaining = [candidate for candidate in candidates if holds(candidate)]
        if len(remaining) < len(candidates):
            candidates = remaining
            used.append(text)
        if len(candidates) == 1:
            break
    assert candidates == [seats]

    listed = ' '.join(f'({number}) {text}' for number, text in enumerate(used, 1))
    question = (
        f'{size} people ({", ".join(sorted(people))}) stand in a row. {listed} '
        'Give the order from left to right (names separated by spaces).'
    )
    return question, ' '.join(answer)


def count(rng, level):
    """Numbers in a range with conditions on divisors and on the digit sum."""
    size = [120, 400, 1200, 4000, 12000][level]
    first = rng.randrange(200, 3000)
    last = first + size + rng.randrange(0, 40)
    p, q = rng.sample([3, 5, 7, 11, 13], 2)
    divisor = rng.randrange(4, 8)
    remainder = rng.randrange(0, divisor)
    total = sum(
        n % p != 0 and n % q != 0 and sum(map(int, str(n))) % divisor == remainder
        for n in range(first, last + 1)
    )
    question = (
        f'How many integers n with {first} <= n <= {last} are divisible by neither {p} nor {q} '
        f'and have a digit sum that leaves remainder {remainder} when divided by {divisor}?'
    )
    return question, str(total)


FAMILIES = (recurrence, trace, paths, order, count)


def make_tasks(seed):
    """Five levels with one task of every family."""
    rng = random.Random(seed)
    tasks = []
    for level in range(5):
        for family in FAMILIES:
            question, answer = family(rng, level)
            name = family.__name__
            task = {'id': f'{name}{level + 1}', 'level': level + 1, 'family': name}
            tasks.append({**task, 'q': question, 'a': answer})
    return tasks


def make_clip(number):
    """Six random digits and three random words."""
    digits = [secrets.randbelow(10) for _ in range(6)]
    words = random.SystemRandom().sample(WORDS, 3)
    return {
        'file': f'memo{number}.wav',
        'digits': ''.join(map(str, digits)),
        'words': words,
        'say': '. '.join([DIGITS[digit] for digit in digits] + words) + '.',
    }


def write_silence(path, seconds=9, rate=16000):
    with wave.open(str(path), 'wb') as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(rate)
        file.writeframes(b'\0\0' * rate * seconds)


def save(name, content):
    path = MATERIALS / name
    if path.exists():
        sys.exit(f'{path} уже есть, не перезаписываю')
    path.write_text(json.dumps(content, ensure_ascii=False, indent=1), encoding='utf-8')


def main():
    (MATERIALS / 'audio').mkdir(parents=True, exist_ok=True)
    questions = [dict(zip(QUESTION_FIELDS, question)) for question in QUESTIONS]
    save('knowledge.json', {'order_seed': secrets.randbits(48), 'questions': questions})
    seed = secrets.randbits(64)
    save('puzzles.json', {'seed': seed, 'tasks': make_tasks(seed)})
    clips = [make_clip(number) for number in range(1, 5)]
    save('audio_plan.json', {'clips': clips, 'silent': 'memo5.wav'})
    write_silence(MATERIALS / 'audio' / 'memo5.wav')
    print('готово:', MATERIALS)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
