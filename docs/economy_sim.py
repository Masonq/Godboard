"""Godboard: симуляция экономики аккаунта (золото/кристаллы).
Запуск: python3 docs/economy_sim.py  — печатает таблицы для docs/economy.md.
Все параметры — те же ключи, что в админке (раздел 7 economy.md)."""
import math

P = dict(
    # матч
    gold_win=60, gold_loss=25, xp_win=40, xp_loss=20, first_win_mult=2,
    full_reward_matches=20, half_reward_matches=10,   # 1–20 = 100%, 21–30 = 50%, дальше 0 золота
    # задания
    daily_quests_gold=200,                             # 3 задания: 50 + 70 + 80
    weekly=[("play", 20, 400, 0), ("win", 10, 400, 0), ("daily_done", 14, 300, 10)],
    streak=[50, 60, 70, 80, 100, 120, 200], streak_day7_crystals=5,
    tutorial_gold=1000,
    # уровни
    max_level=250,
    xp_base=100, xp_step=25, xp_knee=20, xp_step_after=2,          # до 20: 100+25L, дальше +2 за уровень
    lvl_gold_base=100, lvl_gold_step=20, gold_knee=20, gold_step_after=2,  # награда растёт так же (~0.85 зол за 1 опыт)
    lvl5_crystals=5, lvl10_crystals=15, lvl_milestones=(50, 100, 150, 200, 250), lvl_milestone_crystals=50,
    # цены
    hero_gold=15000, hero_cr=300, heroes_paid=10,
    skin_gold=8000, skin_cr=160, event_skin_gold=16000, event_skin_cr=320,
    # обмен
    gold_per_crystal_topup=40,
    gold_packs=[(50, 2000), (150, 6600), (400, 19200)],
    # кристаллы за Stars: (stars, crystals)
    star_packs=[(50, 50), (100, 105), (250, 275), (500, 575), (1000, 1200), (2500, 3250)],
    usd_per_star_buyer=0.02, usd_per_star_payout=0.013,
    # ивент
    event_days=17, event_quest_gold_total=4000, event_crystals_total=30,
)

PLAYERS = [("Казуал", 3), ("Средний", 10), ("Хардкор", 25)]
WINRATE = 0.5


def xp_to_next(level):
    if level >= P["max_level"]:
        return math.inf
    k = P["xp_knee"]
    if level <= k:
        return P["xp_base"] + P["xp_step"] * level
    return P["xp_base"] + P["xp_step"] * k + P["xp_step_after"] * (level - k)


def level_gold(level):  # награда за достижение уровня level
    k = P["gold_knee"]
    if level <= k:
        return P["lvl_gold_base"] + P["lvl_gold_step"] * level
    return P["lvl_gold_base"] + P["lvl_gold_step"] * k + P["gold_step_after"] * (level - k)


def level_crystals(level):
    if level in P["lvl_milestones"]:
        return P["lvl_milestone_crystals"]
    if level % 10 == 0:
        return P["lvl10_crystals"]
    if level % 5 == 0:
        return P["lvl5_crystals"]
    return 0


def match_mult(i):  # i — номер матча за день, с 1
    if i <= P["full_reward_matches"]:
        return 1.0
    if i <= P["full_reward_matches"] + P["half_reward_matches"]:
        return 0.5
    return 0.0


def day_matches(n):
    """Ожидаемое золото и опыт за n матчей при винрейте 50% (первая победа дня ×2 по опыту и золоту)."""
    g = x = 0.0
    for i in range(1, n + 1):
        m = match_mult(i)
        g += m * (WINRATE * P["gold_win"] + (1 - WINRATE) * P["gold_loss"])
        x += WINRATE * P["xp_win"] + (1 - WINRATE) * P["xp_loss"]  # опыт без капа
    # первая победа дня: P(хотя бы 1 победа) * бонус
    p_win = 1 - (1 - WINRATE) ** n
    g += p_win * P["gold_win"] * (P["first_win_mult"] - 1)
    x += p_win * P["xp_win"] * (P["first_win_mult"] - 1)
    return g, x


def simulate(n, days=2000):
    gold, cr, level, xp = float(P["tutorial_gold"]), 0.0, 1, 0.0
    hist = []
    wk_play = wk_win = wk_daily = 0
    for d in range(1, days + 1):
        g, x = day_matches(n)
        gold += g + P["daily_quests_gold"]
        gold += P["streak"][(d - 1) % 7]
        if d % 7 == 0:
            cr += P["streak_day7_crystals"]
        wk_play += n; wk_win += n * WINRATE; wk_daily += 1
        if d % 7 == 0:
            for kind, need, wg, wc in P["weekly"]:
                have = {"play": wk_play, "win": wk_win, "daily_done": wk_daily}[kind]
                if have >= need:
                    gold += wg; cr += wc
            wk_play = wk_win = wk_daily = 0
        xp += x
        while xp >= xp_to_next(level):
            xp -= xp_to_next(level); level += 1
            gold += level_gold(level); cr += level_crystals(level)
        hist.append((d, gold, cr, level))
    return hist


def days_to(hist, target):
    for d, g, _, _ in hist:
        if g >= target:
            return d
    return None


def best_cr_cost_stars(crystals):
    """Сколько Stars минимум нужно на N кристаллов (жадно крупными пакетами + добор)."""
    packs = P["star_packs"]
    # DP: dp[c] — минимум Stars, чтобы получить не меньше c кристаллов
    dp = [0] + [math.inf] * crystals
    for c in range(1, crystals + 1):
        for s, cc in packs:
            dp[c] = min(dp[c], dp[max(0, c - cc)] + s)
    return dp[crystals]


def write_levels_csv(path=None):
    import csv, os
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "economy_levels.csv")
    xpm = {n: day_matches(n)[1] / n for _, n in PLAYERS}   # опыт за матч с учётом первой победы дня
    xpd = {n: day_matches(n)[1] for _, n in PLAYERS}
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["level", "xp_to_next", "xp_total", "matches_to_next_mid", "matches_total_mid",
                    "gold_reward", "crystals_reward", "gold_from_levels_total", "crystals_from_levels_total",
                    "days_casual", "days_mid", "days_hardcore"])
        cum = g = c = 0
        for L in range(1, P["max_level"] + 1):
            need = xp_to_next(L)
            gr = level_gold(L) if L > 1 else 0
            cr = level_crystals(L) if L > 1 else 0
            g += gr; c += cr
            w.writerow([L, "" if need == math.inf else need, cum,
                        "" if need == math.inf else round(need / xpm[10], 1), round(cum / xpm[10]),
                        gr, cr, g, c, math.ceil(cum / xpd[3]), math.ceil(cum / xpd[10]), math.ceil(cum / xpd[25])])
            if need != math.inf:
                cum += need


def main():
    print("== Уровни 1–250 ==")
    tot_xp = sum(xp_to_next(L) for L in range(1, P["max_level"]))
    tot_g = sum(level_gold(L) for L in range(2, P["max_level"] + 1))
    tot_c = sum(level_crystals(L) for L in range(2, P["max_level"] + 1))
    print(f"Опыт 1->250: {tot_xp} | золото за уровни: {tot_g} | кристаллы за уровни: {tot_c}")
    print(f"Сравнение: все герои {P['hero_gold']*P['heroes_paid']} зол; уровни = {tot_g/(P['hero_gold']*P['heroes_paid']):.2f} x всех героев")
    for name, n in PLAYERS:
        h = simulate(n)
        out = []
        for target in (50, 100, 150, 200, 250):
            d = next((d for d, _, _, L in h if L >= target), None)
            out.append(f"{target}: {d} дн ({d/30.4:.1f} мес)" if d else f"{target}: >2000 дн")
        lvl_gold_share = sum(level_gold(L) for L in range(2, h[364][3] + 1)) / (h[364][1] - P["tutorial_gold"])
        print(f"{name}: " + "; ".join(out) + f" | доля уровней в золоте за 1-й год: {lvl_gold_share:.0%}")
    write_levels_csv()

    print("\n== Игроки ==")
    all_heroes = P["hero_gold"] * P["heroes_paid"]
    for name, n in PLAYERS:
        h = simulate(n)
        g1, x1 = day_matches(n)
        d7, d30 = h[6], h[29]
        print(f"{name} ({n} матч/день): матчи {g1:.0f} зол/день, опыт {x1:.0f}/день; "
              f"неделя1: {d7[1]:.0f} зол, {d7[2]:.0f} крист, ур.{d7[3]}; "
              f"30 дней: {d30[1]:.0f} зол, {d30[2]:.0f} крист, ур.{d30[3]}; "
              f"среднее зол/день (дни 1–30): {(d30[1]-P['tutorial_gold'])/30:.0f}")
        print(f"   дней до: героя {days_to(h, P['hero_gold'])}, обычного скина {days_to(h, P['skin_gold'])}, "
              f"ивент-скина {days_to(h, P['event_skin_gold'])}, всех 10 героев {days_to(h, all_heroes)}, "
              f"всех героев + 10 скинов {days_to(h, all_heroes + 10*P['skin_gold'])}")
        ev = (g1 + P['daily_quests_gold'] + sum(P['streak'])/7) * P['event_days'] + P['event_quest_gold_total']
        print(f"   за ивент {P['event_days']} дн. заработает ~{ev:.0f} зол (ивент-скин {P['event_skin_gold']}) "
              f"-> {'хватает' if ev >= P['event_skin_gold'] else 'не хватает'} без накоплений")
        lvl50 = next((d for d, _, _, L in h if L >= 50), None)
        print(f"   уровень 50 на дне: {lvl50}")

    print("\n== Обмен кристаллы -> золото ==")
    for c, g in P["gold_packs"]:
        print(f"{c} крист -> {g} зол ({g/c:.0f} зол/крист)")
    for label, gp, cp in [("герой", P["hero_gold"], P["hero_cr"]), ("скин", P["skin_gold"], P["skin_cr"]),
                          ("ивент-скин", P["event_skin_gold"], P["event_skin_cr"])]:
        topup = math.ceil(gp / P["gold_per_crystal_topup"])
        best_pack = gp / max(g / c for c, g in P["gold_packs"])
        print(f"{label}: прямая цена {cp} крист | докупка всего золота {topup} крист | "
              f"через лучший пакет {best_pack:.0f} крист -> прямая дешевле: {cp < best_pack}")

    print("\n== Пакеты Stars ==")
    for s, c in P["star_packs"]:
        print(f"{s} ⭐ -> {c} крист (бонус {100*(c/s-1):.0f}%), ~${s*P['usd_per_star_buyer']:.2f} игроку, "
              f"~${s*P['usd_per_star_payout']:.2f} нам; {s/c:.3f} ⭐/крист")

    print("\n== Купить всё сразу ==")
    items = [("1 герой", P["hero_cr"]), ("все 10 героев", P["hero_cr"] * P["heroes_paid"]),
             ("обычный скин", P["skin_cr"]), ("ивентовый скин", P["event_skin_cr"]),
             ("10 героев + 15 обычных скинов", P["hero_cr"] * 10 + 15 * P["skin_cr"])]
    for name, c in items:
        st = best_cr_cost_stars(c)
        print(f"{name}: {c} крист -> мин. {st} ⭐ ≈ ${st*P['usd_per_star_buyer']:.2f} "
              f"(нам ≈ ${st*P['usd_per_star_payout']:.2f})")


if __name__ == "__main__":
    main()
