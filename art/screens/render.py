"""Render Godboard screens: python3 art/screens/render.py [width]  (390 -> art/screens/, 430 -> art/screens/w430/)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gb import Screen, HERE

SIZES = {390: 844, 430: 932}
ENEMY = [('koschei', 0, 2, 1), ('set', 1, 0, 1), ('medusa', 1, 4, 2), ('minotaur', 2, 1, 1), ('ares', 2, 3, 2), ('jorogumo', 3, 5, 1)]
OWN = [('thor', 4, 2, 2), ('athena', 4, 4, 1), ('raijin', 5, 1, 1), ('kitsune', 5, 3, 2), ('tengu', 6, 5, 1), ('anubis', 7, 2, 1)]
BENCH = ['loki', 'freya', 'oni']


def scene(w, shop_open):
    s = Screen(w, SIZES[w])
    s.background(); s.board(); s.units(ENEMY, OWN); s.bench(BENCH)
    if shop_open: s.shop()
    s.hud(); s.bottom_bar(shop_open=shop_open)
    return s


def main(w=390):
    out = HERE if w == 390 else os.path.join(HERE, 'w%d' % w)
    print(scene(w, True).save(os.path.join(out, '05_battle_prep.jpg')))
    print(scene(w, False).save(os.path.join(out, '06_battle.jpg')))
    s = scene(w, False); s.reward(); print(s.save(os.path.join(out, '08_reward.jpg')))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 390)
