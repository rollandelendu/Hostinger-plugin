# (dest_start, dest_end, clip, src_in, speed, z0, z1, (cx, cy))  cx,cy in 1080x1920 frame coords
C = (540, 960)
CD88 = (615, 1100); CD90 = (612, 1100); CDFR = (784, 1130)
BODY = [
 (7.25, 10.55, '6090', 5.4, 1, 1.00, 1.06, C),       # For context, 3 years ago... broke
 (10.55, 14.95, '6094', 18.0, 1, 1.05, 1.12, (540, 700)),  # $500,000 ... wholesale broker
 (14.95, 18.20, '6101', 5.5, 1, 1.00, 1.06, C),      # seeing videos of real people
 (18.20, 20.20, '6101', 17.4, 1, 1.10, 1.16, (540, 600)),  # used Claude to become millionaires
 (20.20, 22.90, '6103', 6.0, 1, 1.02, 1.10, (540, 500)),   # lit a fire in me, I want to be next
 (22.90, 26.90, '6100', 6.0, 1, 1.00, 1.08, (540, 700)),   # 12 months ... $83,000 a month
 (26.90, 30.40, '6100', 14.0, 1, 1.12, 1.18, (540, 700)),  # $2,800 a week
 (30.40, 32.50, '6100', 24.0, 1, 1.00, 1.05, (540, 700)),  # $4,000 a day
 (32.50, 34.60, '6095', 22.0, 1, 1.05, 1.10, (540, 700)),  # $167 an hour
 (34.60, 37.20, '6097', 56.0, 1, 1.10, 1.16, (540, 600)),  # $2.07 per minute
 (37.20, 41.80, '6090', 0.3, 1, 2.30, 2.90, CD90),   # 0.46 cents every second (countdown)
 (41.80, 44.40, '6091', 7.2, 1, 1.00, 1.05, C),      # why I'm sharing this (banana walk-by)
 (44.40, 46.75, '6091', 15.7, 1, 1.03, 1.08, C),     # so I don't have a choice
 (46.75, 49.30, '6098', 18.0, 1, 1.15, 1.22, (540, 500)),  # if we fail, we fail in public
 (49.30, 53.70, '6095', 8.1, 1, 1.00, 1.05, (540, 800)),   # when we crush it ... day zero
 (53.70, 56.90, '6095', 38.0, 1, 1.05, 1.10, (540, 900)),  # blueprint, copy me
 (56.90, 60.70, '6092', 9.5, 1, 1.00, 1.08, C),      # enough talking, no time, plan of attack
 (60.70, 63.20, '6097', 12.0, 1, 1.00, 1.06, (540, 600)),  # tell Claude everything I know
 (63.20, 65.20, '6097', 28.0, 1, 1.08, 1.14, (540, 600)),  # share every skill set
 (65.20, 67.70, '6087', 250.0, 1, 1.10, 1.18, (500, 800)), # let Claude go to work (tub laptop)
 (67.70, 70.25, '6098', 55.0, 1, 1.05, 1.12, (540, 500)),  # one million dollar plan
 (70.25, 73.25, '6101', 12.0, 1, 1.00, 1.06, (540, 600)),  # next video, share the plan
 (73.25, 76.80, '6103', 9.0, 1, 1.00, 1.06, (540, 600)),   # follow along, save this video
 (76.80, 79.30, '6103', 17.6, 1, 1.00, 1.08, (540, 900)),  # hit the follow button (FOLLOW sign)
]
HOOKS = {
 'A': [(0.0, 5.75, '6087', 0.0, 95.3, 1.00, 1.00, C),           # bathtub time-lapse
       (5.75, 7.25, '6088', 0.5, 1, 2.30, 2.75, CD88)],         # only 2 days away
 'B': [(0.0, 5.75, '6092', 9.0, 1, 1.00, 1.06, C),              # fridge opens, countdown inside
       (5.75, 7.25, '6092', 14.75, 1, 1.80, 2.20, CDFR)],
 'C': [(0.0, 1.18, '6095', 8.3, 1.7, 1.00, 1.02, (540, 800)),   # book pile slammed down
       (1.18, 5.75, '6095', 10.3, 1, 1.02, 1.10, (540, 800)),
       (5.75, 7.25, '6088', 0.5, 1, 2.30, 2.75, CD88)],
}
def cuts(v):
    body = list(BODY)
    if v == 'B':   # fridge already used as hook: mantel walk-by instead
        body = [c if c[2] != '6092' else (c[0], c[1], '6094', 12.0, 1, 1.00, 1.06, (540, 700)) for c in body]
    if v == 'C':   # book slam already used as hook: him arranging the books instead
        body = [c if not (c[2] == '6095' and c[3] == 8.1) else (c[0], c[1], '6097', 26.0, 1, 1.00, 1.06, (540, 700)) for c in body]
    return HOOKS[v] + body
