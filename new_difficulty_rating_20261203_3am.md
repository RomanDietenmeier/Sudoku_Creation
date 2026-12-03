I rebuilt the human rating in human_rate.ipynb and ran the whole notebook: all checks pass and both output files are rewritten. Your impression was right. None of your 2,232 generated puzzles is Beginner level, and only 14% are Easy.

What made your "Easy" puzzles hard

Too few clues. Your book's easy puzzles have 29–39 clues (median 33). Your generated ones have 21–29 (median 24).
Fewer moves to choose from. At each step a book easy puzzle offers about 12 cells you can fill straight away. Your generated ones offer 4–6. A larger study of real solving times (Pelánek) found this "how many moves are available" effect matters a lot.
Harder singles. The book's easy puzzles are almost all solved with "only place in a 3×3 box" moves, which grading tools rate easiest. Your generated ones mostly need the harder row/column and "only digit for this cell" versions. The old rating counted all of these as the same.
The book's "hard" puzzles weren't guessing puzzles. The old solver was missing common techniques (W-wing, XYZ-wing, coloring, chains), so it called them "guess".
What I found on clue counts

Across studies, clue count only weakly predicts how long people take (correlation about 0.25). I only use it as a minimum for Beginner (30 or more clues). In your data, easy puzzles have 29+ clues. Book advanced and hard puzzles overlap heavily (24–33 clues), and there technique decides the level, not clue count.

The new scale

Level	Hardest technique needed
Beginner	only the last empty cell in a unit, or "only place in a box"; plus ≥ 8 moves available per step and ≥ 30 clues
Easy	hidden single in a row/column, ≥ 5 moves available per step
Medium	naked single
Hard	pointing, claiming, naked/hidden pairs
Expert	triples, X-wing, swordfish, XY-, XYZ- and W-wing, coloring, unique rectangle
Extreme	chains (X-chain, XY-chain)
Hell	trial and error: nothing logical works, so you have to guess
human_rating = level × 1000 + effort. Effort adds up a cost for every step. The first use of a technique costs more than repeats. Every placement also costs extra when few moves are available, because the next move is harder to spot. The level always decides first, and effort only sorts puzzles within a level.

Check against your book (the book's labels against the new rating):

book label	Beginner	Easy	Medium	Hard	Expert	Extreme	Hell
easy (51)	40	9	2				
advanced (53)		1	2	47	3		
hard (49)				1	38	9	1
The solver also reaches the saved solution for every puzzle, so none of the new techniques removes a correct digit.

Your generated puzzles under the new rating:

Level	Count	Share
Beginner	0	0%
Easy	317	14%
Medium	597	27%
Hard	423	19%
Expert	338	15%
Extreme	195	9%
Hell	362	16%
Even the Easy ones average about 6 moves per step against 12 for the book, so they're at the hard end of easy. The rating can't create easier puzzles; that would need the generator to stop removing clues earlier. You chose to leave the generator as it is, but I can do that later.

Changes to the output files:

Both .jsonl files now use level_name instead of difficulty. They also have new mean_moves and techniques fields.
The calibration cell reads the three book files if they exist. They're git-ignored, so on another machine it just skips them.
A full run takes about 30 seconds.
I replaced the whole notebook. The old version is still in git. If the tab is open in VS Code, reload it from disk without saving.
Sources:

Pelánek – Difficulty Rating of Sudoku Puzzles: An Overview and Evaluation (arXiv 1403.7373)
Pelánek – Difficulty Rating of Sudoku Puzzles by a Computational Model
Sudoku Explainer rating FAQ
HoDoKu – Creating Sudokus (rating rules)
Sudoku of the Day – difficulty scoring
SudokuWiki – Grading Puzzles
Puzzlemadness – How we make Sudoku
BrainBashers – difficulty
Ercsey-Ravasz & Toroczkai – The Chaos Within Sudoku (Sci. Rep. 2012)
Mathematics of Sudoku (Wikipedia)