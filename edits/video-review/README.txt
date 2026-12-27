Card audio: card.py's own audio started 0.69 s early (Dec 2026). After rendering a card, rebuild its audio with
  python3 cardaudio.py cards/cN.mov cards/cNb.mov <play_start> -19 a1 b1 [a2 b2]
then run audit.py on the final file: every piece should read audio ~0.005 and video 0 (+-1 frame).
