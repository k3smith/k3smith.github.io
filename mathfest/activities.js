// activities.js: single source of truth for the MathFest activities page.
//
// To add an activity: add an entry below and put its PDFs in /mathfest/files/<id>/.
// To add an interactive version later: build it at /mathfest/interactive/<id>/index.html
// and set `interactive` on the activity to that path. The page shows a "Play online" button
// for any activity that has one.
// Set `retired: true` for activities no longer run at festivals; they show under "From past festivals".

const MATHFEST_ACTIVITIES = [
  {
    id: 'tower-of-rings',
    name: 'Tower of Rings',
    tagline: 'Move the whole stack, one ring at a time, in as few moves as possible.',
    description:
      'The classic Tower of Hanoi puzzle. Students start with one or two rings, discover the pattern in the fewest moves, ' +
      'and work up to a formula and the famous 64-ring legend.',
    topics: ['Patterns', 'Recursion', 'Exponents'],
    materials: 'Ring sets (or coins, washers, or paper circles) and three pegs',
    files: [
      { label: 'Student sheets', href: 'files/tower-of-rings/tower-of-rings-student.pdf', pages: 8 },
      { label: 'Leader guide', href: 'files/tower-of-rings/tower-of-rings-leader-guide.pdf', pages: 14, leader: true },
    ],
    interactive: 'interactive/tower-of-rings/',
  },
  {
    id: 'last-chip',
    name: 'The Last Chip',
    tagline: 'Two players, one pile of chips. Who can take the last chip?',
    description:
      'A family of two-player strategy games. At each level the rule for what you may take changes, but the questions stay ' +
      'the same: is it better to go first or second, and how can you win every time?',
    topics: ['Odd and even', 'Multiples', 'Powers of 2', 'Fibonacci numbers'],
    materials: 'About 20 two-sided chips per pair of players',
    files: [
      { label: 'Student sheets', href: 'files/last-chip/last-chip-student.pdf', pages: 7 },
      { label: 'Leader guide', href: 'files/last-chip/last-chip-leader-guide.pdf', pages: 11, leader: true },
    ],
    interactive: null,
  },
  {
    id: 'game-of-chance',
    name: 'Game of Chance',
    tagline: 'Roll the dice. Find the patterns. Beat the odds.',
    description:
      'Students roll, tally, and keep score, then discover that luck has patterns. Later levels use what they found to make ' +
      'smarter choices in two classic dice games, Pig and Chicago.',
    topics: ['Data and tallies', 'Probability', 'Expected value'],
    materials: 'Six-sided dice (or dice-in-dice), score sheets, pencils',
    files: [
      { label: 'Student sheets', href: 'files/game-of-chance/game-of-chance-student.pdf', pages: 7 },
      { label: 'Leader guide', href: 'files/game-of-chance/game-of-chance-leader-guide.pdf', pages: 11, leader: true },
    ],
    interactive: null,
  },
  {
    id: 'dinner-for-dogs',
    name: 'Dinner for Dogs',
    tagline: 'Measure out each dog’s dinner using only a 3-ounce and a 5-ounce cup.',
    description:
      'Each dog needs an exact amount of food, but you only have two cups. Students fill, pour, and dump to find a way, ' +
      'count their steps, and at the top level write equations like 3x + 5y = 11.',
    topics: ['Measurement', 'Problem solving', 'Linear equations'],
    materials: '3-oz and 5-oz cups, a bowl, and dry food or rice',
    files: [
      { label: 'Dog cards with rules', href: 'files/dinner-for-dogs/dinner-for-dogs-cards-with-rules.pdf', pages: 18 },
      { label: 'Algebra challenge cards', href: 'files/dinner-for-dogs/dinner-for-dogs-algebra-challenge.pdf', pages: 4 },
      { label: 'Leader guide', href: 'files/dinner-for-dogs/dinner-for-dogs-leader-guide.pdf', pages: 12, leader: true },
    ],
    interactive: null,
  },
  {
    id: 'tiling-torment',
    name: 'Tiling Torment',
    tagline: 'Can you cover the board with these tiles, with no gaps and no overlaps?',
    description:
      'Students try to tile boards with dominoes and other shapes, then use area and a checkerboard coloring argument to ' +
      'prove when a tiling is impossible.',
    topics: ['Area', 'Divisibility', 'Proof'],
    materials: 'Paper boards and cut-out tiles',
    files: [
      { label: 'Student sheets', href: 'files/tiling-torment/tiling-torment-student.pdf', pages: 10 },
      { label: 'Leader guide', href: 'files/tiling-torment/tiling-torment-leader-guide.pdf', pages: 8, leader: true },
    ],
    interactive: null,
    retired: true,
  },
  {
    id: 'candy-conundrum',
    name: 'The Candy Conundrum',
    tagline: 'How many different flavors can you make from a handful of candies?',
    description:
      'Every combination of candies makes a new flavor. Students count the flavors for one color, then two, and look for a ' +
      'rule that works for any number of candies.',
    topics: ['Counting', 'Combinations', 'Patterns'],
    materials: 'Colored candies or counters',
    files: [
      { label: 'Student sheets', href: 'files/candy-conundrum/candy-conundrum-student.pdf', pages: 6 },
      { label: 'Leader guide', href: 'files/candy-conundrum/candy-conundrum-leader-guide.pdf', pages: 12, leader: true },
    ],
    interactive: null,
    retired: true,
  },
];
