"""Lines that keep a finding of pipeline/lint_playable.py on purpose, each with its reason (the check lists an entry
that no line needs any more). Three kinds stand here and no other:

  - a line a coach gave, kept move for move;
  - a plan the lesson teaches by name, where the pawn in front of the king is the plan (the h-pawn's march against the
    Caro-Kann's bishop, the pawns thrown at a king that castled into a pin);
  - a line that is a move or two short of castling when it reaches its full length, with every move in between forced
    (something to take back, a piece to save): its plan says to castle.

Anything else is fixed in the line itself: a move in content/deepen_fixes.py or content/natural_fixes.py, or the draft."""

W = {
  # the Caro-Kann's h-pawn at the bishop, stopped by Black's own h-pawn: the lesson's plan. The knight goes round to
  # the square in front of the bishop and the king castles short behind a pawn that is blocked and can't be attacked
  'lesson:ck-h5': 'a plan the lesson teaches by name',
}

B = {
  # White castled into the pin, and the g- and h-pawns go at that king: the Italian's own attack, taught by name. Your
  # king stays in the middle behind it and castles long when the queen has moved (the plan says so)
  'bi-oo-bg5': 'a plan the lesson teaches by name',
  'ba-bc4-nf3oo': 'a plan the lesson teaches by name',
  # the French with White's f-pawn up and the middle shut: castling short walks into those pawns (the engine puts it at
  # a pawn worse), and behind the closed middle the king is safe where it stands. The plan is written out for these three
  'bfr-f4-e5': 'a plan the lesson teaches by name',
  'bfr-f4-e5c3': 'a plan the lesson teaches by name',
  'bfr-f4-e5nf3c3': 'a plan the lesson teaches by name',
  # the Kan: the e-pawn is won with the bishop already out, and the queen has to step away twice. Every move is the one
  # there is, the line is at its full length, and castling is the next move (the plan says so)
  'bsi-open': 'a forced run a move short of castling',
  'bsi-open-nc3': 'a forced run a move short of castling',
  'bsi-d4-nf3': 'a forced run a move short of castling',
}
