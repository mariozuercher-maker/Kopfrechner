{\rtf1\fbidis\ansi\ansicpg1252\deff0\nouicompat\deflang2055{\fonttbl{\f0\fnil\fcharset0 Calibri;}{\f1\fnil\fcharset1 Cambria Math;}{\f2\fnil\fcharset1 Segoe UI Emoji;}{\f3\fnil Calibri;}{\f4\fnil\fcharset1 Segoe UI Symbol;}{\f5\fnil\fcharset1 Segoe UI Symbol;}}
{\*\generator Riched20 10.0.22621}{\*\mmathPr\mmathFont1\mwrapIndent1440 }\viewkind4\uc1 
\pard\sa200\sl276\slmult1\f0\fs22\lang7 import json\par
import os\par
import random\par
import time\par
from dataclasses import dataclass, field, asdict\par
from typing import Dict, List, Tuple\par
\par
import streamlit as st\par
\par
SAVE_FILE = "kopfrechner_streamlit.json"\par
\par
# --------------------------- Datenmodelle --------------------------- #\par
@dataclass\par
class Profile:\par
    level: int = 1\par
    xp: int = 0\par
    coins: int = 0\par
    best_score: int = 0\par
    achievements: List[str] = field(default_factory=list)\par
\par
    def add_xp(self, amount: int) -> None:\par
        self.xp += amount\par
        while self.xp >= self.xp_to_next():\par
            self.xp -= self.xp_to_next()\par
            self.level += 1\par
\par
    def xp_to_next(self) -> int:\par
        return 150 + (self.level - 1) * 15\par
\par
\par
@dataclass\par
class Settings:\par
    difficulty: str = "Mittel"   # "Leicht", "Mittel", "Schwer", "Irre"\par
    theme: str = "Klassisch (gemischt)"\par
    ops: Dict[str, bool] = field(default_factory=lambda: \{"+": True, "-": True, "\'d7": True, "\'f7": True\})\par
\par
\par
# --------------------------- Persistenz --------------------------- #\par
def default_store() -> dict:\par
    return \{\par
        "players": \{\},           # name -> Profile-dict\par
        "active_player": None,\par
        "settings": asdict(Settings()),\par
        "highscores": []         # list of \{name, score, date, difficulty, theme\}\par
    \}\par
\par
def load_store() -> dict:\par
    if not os.path.exists(SAVE_FILE):\par
        return default_store()\par
    try:\par
        with open(SAVE_FILE, "r", encoding="utf-8") as f:\par
            data = json.load(f)\par
        # sanity-merge\par
        base = default_store()\par
        base.update(data)\par
        return base\par
    except Exception:\par
        return default_store()\par
\par
def save_store(store: dict):\par
    with open(SAVE_FILE, "w", encoding="utf-8") as f:\par
        json.dump(store, f, ensure_ascii=False, indent=2)\par
\par
def dict_to_profile(d: dict) -> Profile:\par
    return Profile(\par
        level=d.get("level", 1),\par
        xp=d.get("xp", 0),\par
        coins=d.get("coins", 0),\par
        best_score=d.get("best_score", 0),\par
        achievements=list(d.get("achievements", [])),\par
    )\par
\par
def profile_to_dict(p: Profile) -> dict:\par
    return \{\par
        "level": p.level,\par
        "xp": p.xp,\par
        "coins": p.coins,\par
        "best_score": p.best_score,\par
        "achievements": list(p.achievements),\par
    \}\par
\par
\par
# --------------------------- Aufgabengenerierung --------------------------- #\par
def difficulty_ranges(diff: str) -> Tuple[int, int]:\par
    if diff == "Leicht":\par
        return 1, 10\par
    if diff == "Mittel":\par
        return 2, 20\par
    if diff == "Schwer":\par
        return 5, 50\par
    return 10, 99  # Irre\par
\par
def pick_operation(ops: dict) -> str:\par
    enabled = [op for op, on in ops.items() if on]\par
    return random.choice(enabled) if enabled else "+"\par
\par
def make_problem_classic(settings: Settings) -> Tuple[str, int]:\par
    lo, hi = difficulty_ranges(settings.difficulty)\par
    op = pick_operation(settings.ops)\par
    a = random.randint(lo, hi)\par
    b = random.randint(lo, hi)\par
\par
    if op == "+":\par
        return f"\{a\} + \{b\}", a + b\par
    if op == "-":\par
        if a < b:\par
            a, b = b, a\par
        return f"\{a\} - \{b\}", a - b\par
    if op == "\'d7":\par
        if settings.difficulty in ("Leicht", "Mittel"):\par
            a = random.randint(lo, min(12, hi))\par
            b = random.randint(lo, min(12, hi))\par
        return f"\{a\} \'d7 \{b\}", a * b\par
    # \'f7\par
    b = random.randint(lo, hi)\par
    res = random.randint(lo, hi)\par
    a = b * res\par
    return f"\{a\} \'f7 \{b\}", res\par
\par
def make_problem_theme(settings: Settings) -> Tuple[str, int]:\par
    theme = settings.theme\par
    lo, hi = difficulty_ranges(settings.difficulty)\par
\par
    if theme == "Klassisch (gemischt)":\par
        return make_problem_classic(settings)\par
\par
    if theme == "1\'d71 bis 10":\par
        op = random.choice(["\'d7", "\'f7"])\par
        a = random.randint(1, 10)\par
        b = random.randint(1, 10)\par
        if op == "\'d7":\par
            return f"\{a\} \'d7 \{b\}", a * b\par
        else:\par
            res = random.randint(1, 10)\par
            a = b * res\par
            return f"\{a\} \'f7 \{b\}", res\par
\par
    if theme == "Zehner\'fcbergang +":\par
        a = random.randint(5, 89)\par
        b_units_needed = 10 - (a % 10)\par
        b = random.randint(max(1, b_units_needed), min(20, 99 - a))\par
        return f"\{a\} + \{b\}", a + b\par
\par
    if theme == "Verdoppeln/Halbieren":\par
        if random.random() < 0.5:\par
            a = random.randint(lo, hi)\par
            return f"\{a\} \'d7 2", a * 2\par
        else:\par
            res = random.randint(lo, hi)\par
            a = res * 2\par
            return f"\{a\} \'f7 2", res\par
\par
    if theme == "Quadratzahlen":\par
        nmax = 12 if settings.difficulty in ("Leicht", "Mittel") else 20\par
        n = random.randint(1, nmax)\par
        return f"\{n\} \'d7 \{n\}", n * n\par
\par
    return make_problem_classic(settings)\par
\par
def make_problem(settings: Settings) -> Tuple[str, int]:\par
    return make_problem_theme(settings)\par
\par
def make_choices(correct: int) -> List[int]:\par
    choices = \{correct\}\par
    deltas = [1, 2, 3, 5, 7, 10, 12, 15]\par
    tries = 0\par
    while len(choices) < 4 and tries < 100:\par
        tries += 1\par
        d = random.choice(deltas)\par
        cand = correct + random.choice([-1, 1]) * d\par
        if cand != correct:\par
            choices.add(cand)\par
    while len(choices) < 4:\par
        choices.add(correct + random.randint(-20, 20))\par
    return random.sample(list(choices), 4)\par
\par
\par
# --------------------------- Streamlit State --------------------------- #\par
def init_state():\par
    if "store" not in st.session_state:\par
        st.session_state.store = load_store()\par
    if "settings" not in st.session_state:\par
        sdata = st.session_state.store.get("settings", \{\})\par
        st.session_state.settings = Settings(\par
            difficulty=sdata.get("difficulty", "Mittel"),\par
            theme=sdata.get("theme", "Klassisch (gemischt)"),\par
            ops=sdata.get("ops", \{"+": True, "-": True, "\'d7": True, "\'f7": True\}),\par
        )\par
    if "player_name" not in st.session_state:\par
        st.session_state.player_name = st.session_state.store.get("active_player")\par
    if "profile" not in st.session_state:\par
        pname = st.session_state.player_name\par
        prof = dict_to_profile(st.session_state.store.get("players", \{\}).get(pname, \{\})) if pname else Profile()\par
        st.session_state.profile = prof\par
\par
    # Game runtime state\par
    defaults = dict(\par
        running=False,\par
        start_time=None,\par
        time_total=60,\par
        score=0,\par
        streak=0,\par
        best_streak=0,\par
        total=0,\par
        correct_count=0,\par
        question=None,\par
        answer=None,\par
        options=[],\par
    )\par
    for k, v in defaults.items():\par
        st.session_state.setdefault(k, v)\par
\par
def new_round():\par
    q, ans = make_problem(st.session_state.settings)\par
    st.session_state.question = q\par
    st.session_state.answer = ans\par
    st.session_state.options = make_choices(ans)\par
\par
def start_game():\par
    st.session_state.running = True\par
    st.session_state.start_time = time.time()\par
    st.session_state.score = 0\par
    st.session_state.streak = 0\par
    st.session_state.best_streak = 0\par
    st.session_state.total = 0\par
    st.session_state.correct_count = 0\par
    new_round()\par
\par
def accuracy() -> float:\par
    t = st.session_state.total\par
    c = st.session_state.correct_count\par
    return 0.0 if t == 0 else (c / t) * 100.0\par
\par
def add_achievement(p: Profile, label: str):\par
    if label not in p.achievements:\par
        p.achievements.append(label)\par
\par
def unlock_achievements():\par
    p = st.session_state.profile\par
    if st.session_state.correct_count == 1:\par
        add_achievement(p, "Erster Treffer")\par
    if st.session_state.best_streak >= 5:\par
        add_achievement(p, "Hei\'df gelaufen (Streak 5)")\par
    if st.session_state.best_streak >= 10:\par
        add_achievement(p, "Feuer frei (Streak 10)")\par
    if st.session_state.score >= 25:\par
        add_achievement(p, "25 Punkte!")\par
    if accuracy() >= 90 and st.session_state.total >= 20:\par
        add_achievement(p, "Pr\'e4zisionsmeister (\f1\u8805?\f0 90%)")\par
    if st.session_state.settings.difficulty == "Irre" and st.session_state.score >= 15:\par
        add_achievement(p, "Irre und stolz drauf")\par
\par
def handle_answer(val: int):\par
    if not st.session_state.running:\par
        return\par
    st.session_state.total += 1\par
    if val == st.session_state.answer:\par
        st.session_state.correct_count += 1\par
        st.session_state.streak += 1\par
        st.session_state.best_streak = max(st.session_state.best_streak, st.session_state.streak)\par
        st.session_state.score += 1 + st.session_state.streak // 5\par
        # kleine Zeitbelohnung: verschiebe Startzeit um 2s nach hinten\par
        st.session_state.start_time += 2\par
        # XP & Coins\par
        st.session_state.profile.add_xp(5)\par
        st.session_state.profile.coins += 1\par
        unlock_achievements()\par
        new_round()\par
    else:\par
        st.session_state.streak = 0\par
        # Zeitstrafe: verschiebe Startzeit 3s nach vorne (zieht Zeit ab)\par
        st.session_state.start_time -= 3\par
\par
def remaining_time() -> int:\par
    if not st.session_state.running or st.session_state.start_time is None:\par
        return st.session_state.time_total\par
    elapsed = time.time() - st.session_state.start_time\par
    left = int(round(st.session_state.time_total - elapsed))\par
    return max(0, left)\par
\par
def game_over_if_needed():\par
    if not st.session_state.running:\par
        return False\par
    if remaining_time() <= 0:\par
        st.session_state.running = False\par
        # Bestleistung & XP-Bonus\par
        p = st.session_state.profile\par
        p.best_score = max(p.best_score, st.session_state.score)\par
        p.add_xp(int(10 + st.session_state.score * 2 + st.session_state.best_streak))\par
        # Highscore speichern\par
        entry = \{\par
            "name": st.session_state.player_name or "Unbekannt",\par
            "score": int(st.session_state.score),\par
            "date": time.strftime("%Y-%m-%d %H:%M"),\par
            "difficulty": st.session_state.settings.difficulty,\par
            "theme": st.session_state.settings.theme,\par
        \}\par
        st.session_state.store.setdefault("highscores", []).append(entry)\par
        st.session_state.store["highscores"] = sorted(\par
            st.session_state.store["highscores"],\par
            key=lambda x: (-x.get("score", 0), x.get("date", "")),\par
        )[:200]\par
        # Profile & Settings sichern\par
        pname = st.session_state.player_name\par
        if pname:\par
            st.session_state.store.setdefault("players", \{\})[pname] = profile_to_dict(p)\par
        st.session_state.store["active_player"] = pname\par
        st.session_state.store["settings"] = asdict(st.session_state.settings)\par
        save_store(st.session_state.store)\par
        return True\par
    return False\par
\par
\par
# --------------------------- UI --------------------------- #\par
def sidebar():\par
    st.sidebar.title("\f2\u9881?\u-497?\f3  \f0 Einstellungen")\par
\par
    # Spielerwahl\par
    store = st.session_state.store\par
    players = sorted(list(store.get("players", \{\}).keys()))\par
    new_name = st.sidebar.text_input("Neuen Spieler anlegen", value="", placeholder="Name eingeben\f3\'85\f0 ")\par
    cols = st.sidebar.columns([1, 1])\par
    if cols[0].button("\f4\u10133?\f3  \f0 Anlegen", use_container_width=True):\par
        name = new_name.strip()\par
        if not name:\par
            st.sidebar.warning("Bitte einen g\'fcltigen Namen eingeben.")\par
        elif name in players:\par
            st.sidebar.info("Name existiert bereits \f3\endash  unten ausw\f0\'e4hlen.")\par
        else:\par
            st.session_state.player_name = name\par
            st.session_state.profile = Profile()\par
            store.setdefault("players", \{\})[name] = profile_to_dict(st.session_state.profile)\par
            store["active_player"] = name\par
            save_store(store)\par
            st.experimental_rerun()\par
\par
    if players:\par
        current = st.sidebar.selectbox("Spieler w\'e4hlen", options=["\f3\emdash  bitte w\f0\'e4hlen \f3\emdash "] + players,\par
                                       index=(players.index(st.session_state.player_name)+1 if st.session_state.player_name in players else 0))\par
        if current != "\emdash  bitte w\f0\'e4hlen \f3\emdash ":\par
            if current != st.session_state.player_name:\par
                st.session_state.player_name = current\par
                st.session_state.profile = dict_to_profile(store.get("players", \{\}).get(current, \{\}))\par
                store["active_player"] = current\par
                save_store(store)\par
                st.experimental_rerun()\par
    else:\par
        st.sidebar.info("Noch keine Spieler vorhanden. Namen eingeben und \'84Anlegen\ldblquote  klicken.")\par
\par
    # Schwierigkeit & Thema\par
    st.sidebar.markdown("---")\par
    st.sidebar.subheader("\f5\u-10180?\u-8273?\f3  \f0 Spiel")\par
    st.session_state.settings.difficulty = st.sidebar.select_slider(\par
        "Schwierigkeit", options=["Leicht", "Mittel", "Schwer", "Irre"],\par
        value=st.session_state.settings.difficulty\par
    )\par
    themes = ["Klassisch (gemischt)", "1\'d71 bis 10", "Zehner\'fcbergang +", "Verdoppeln/Halbieren", "Quadratzahlen"]\par
    st.session_state.settings.theme = st.sidebar.selectbox("Themenpack", themes, index=themes.index(st.session_state.settings.theme))\par
\par
    # Operatoren nur f\'fcr klassisch (gemischt) sinnvoll\par
    if st.session_state.settings.theme == "Klassisch (gemischt)":\par
        st.sidebar.caption("Aktive Operatoren")\par
        cols = st.sidebar.columns(4)\par
        for i, op in enumerate(["+", "-", "\'d7", "\'f7"]):\par
            st.session_state.settings.ops[op] = cols[i].checkbox(op, value=st.session_state.settings.ops.get(op, True))\par
    else:\par
        # setze alle an, hat hier keine Wirkung \f3\endash  Regeln kommen vom Themenpack\par
        st.session_state.settings.ops = \{"+": True, "-": True, "\f0\'d7": True, "\'f7": True\}\par
\par
    # Highscore-Ansicht\par
    st.sidebar.markdown("---")\par
    if st.sidebar.button("\f5\u-10180?\u-8250?\f3  \f0 Highscores anzeigen", use_container_width=True):\par
        st.session_state["show_highscores"] = True\par
    if st.sidebar.button("\f5\u-10179?\u-9026?\f3  \f0 Speichern", use_container_width=True):\par
        # Speichern von Settings/Profil\par
        pname = st.session_state.player_name\par
        if pname:\par
            store.setdefault("players", \{\})[pname] = profile_to_dict(st.session_state.profile)\par
        store["active_player"] = pname\par
        store["settings"] = asdict(st.session_state.settings)\par
        save_store(store)\par
        st.sidebar.success("Gespeichert.")\par
\par
\par
def highscores_view():\par
    if not st.session_state.get("show_highscores"):\par
        return\par
    st.markdown("## \f5\u-10180?\u-8250?\f3  \f0 Highscores")\par
    items = list(st.session_state.store.get("highscores", []))\par
    c1, c2, c3 = st.columns(3)\par
    diff = c1.selectbox("Filter Schwierigkeit", ["Alle", "Leicht", "Mittel", "Schwer", "Irre"])\par
    theme = c2.selectbox("Filter Thema", ["Alle", "Klassisch (gemischt)", "1\'d71 bis 10", "Zehner\'fcbergang +", "Verdoppeln/Halbieren", "Quadratzahlen"])\par
    if diff != "Alle":\par
        items = [i for i in items if i.get("difficulty") == diff]\par
    if theme != "Alle":\par
        items = [i for i in items if i.get("theme") == theme]\par
    items.sort(key=lambda x: (-x.get("score", 0), x.get("date", "")))\par
    if not items:\par
        st.info("Noch keine Eintr\'e4ge.")\par
        return\par
    st.dataframe(\par
        [\{"Rang": i+1, "Name": it["name"], "Score": it["score"], "Datum": it["date"], "Diff": it["difficulty"], "Thema": it["theme"]\}\par
         for i, it in enumerate(items[:50])],\par
        use_container_width=True,\par
        hide_index=True\par
    )\par
    if st.button("Schlie\'dfen"):\par
        st.session_state["show_highscores"] = False\par
        st.experimental_rerun()\par
\par
\par
def header():\par
    p = st.session_state.profile\par
    st.markdown("# \f2\u-10178?\u-8736?\f3  \f0 KopfRechner Arcade \f3\endash  Web")\par
    c1, c2, c3, c4 = st.columns([2, 1, 1, 1])\par
    c1.write(f"**\f5\u-10179?\u-9116?\f3  \f0 Spieler:** \{st.session_state.player_name or '\f3\emdash '\}")\par
    c2.metric("Level", p.level)\par
    c3.metric("XP", f"\{p.xp\}/\{p.xp_to_next()\}")\par
    c4.metric("Coins", p.coins)\par
    st.caption(f"\f5\u-10180?\u-8273?\f3  \f0 Thema: **\{st.session_state.settings.theme\}** \f3\endash  Schwierigkeit: **\{st.session_state.settings.difficulty\}**")\par
\par
\par
def game_area():\par
    over = game_over_if_needed()\par
    # Timer & Stats\par
    r = remaining_time()\par
    st.progress(max(0, min(100, int(r / st.session_state.time_total * 100))))\par
    stats = st.columns(4)\par
    stats[0].metric("\f2\u9201?\u-497?\f3  \f0 Restzeit (s)", r)\par
    stats[1].metric("Punkte", st.session_state.score)\par
    stats[2].metric("Streak", st.session_state.streak)\par
    stats[3].metric("Best-Streak", st.session_state.best_streak)\par
\par
    if not st.session_state.running:\par
        if over:\par
            st.success(\par
                f"**Zeit ist um!**  Punkte: \{st.session_state.score\} \'b7 "\par
                f"Beste Streak: \{st.session_state.best_streak\} \'b7 "\par
                f"Trefferquote: \{accuracy():.0f\}%  \\n"\par
                f"Bestleistung \{st.session_state.player_name\}: \{st.session_state.profile.best_score\} Punkte  \\n"\par
                f"Eintrag in Highscores wurde gespeichert."\par
            )\par
        st.button("\f5\u-10179?\u-8959?\f3  \f0 Neu starten", on_click=start_game, type="primary")\par
        return\par
\par
    # Aufgabe\par
    st.markdown("## Frage")\par
    st.markdown(f"### **\{st.session_state.question\}**")\par
\par
    # Optionen\par
    cols = st.columns(2)\par
    for i, val in enumerate(st.session_state.options):\par
        if cols[i % 2].button(str(val), use_container_width=True):\par
            handle_answer(val)\par
            st.experimental_rerun()\par
\par
    # Freitexteingabe (Enter = OK)\par
    with st.form("eingabe"):\par
        guess = st.text_input("Oder tippe die L\'f6sung und best\'e4tige:", value="")\par
        submitted = st.form_submit_button("Antwort pr\'fcfen")\par
        if submitted:\par
            try:\par
                handle_answer(int(guess.strip()))\par
            except Exception:\par
                pass\par
            st.experimental_rerun()\par
\par
    # Kleiner Refresh-Button, falls man den Countdown \f3\'84live\ldblquote  sehen will\par
    st.caption("\f5\u-10179?\u-8956?\f3  \f0 Der Timer aktualisiert bei Aktionen automatisch. Auf Wunsch hier manuell aktualisieren:")\par
    st.button("\f5\u-10179?\u-8956?\f3  \f0 Aktualisieren", on_click=lambda: None)\par
\par
\par
def achievements_view():\par
    p = st.session_state.profile\par
    if not p.achievements:\par
        st.caption("Noch keine Erfolge freigeschaltet.")\par
        return\par
    st.markdown("### \f5\u-10180?\u-8251?\f3  \f0 Erfolge")\par
    st.write(", ".join(sorted(p.achievements)))\par
\par
\par
def main():\par
    st.set_page_config(page_title="KopfRechner Arcade \f3\endash  Web", page_icon="\f2\u-10178?\u-8736?\f0 ", layout="centered")\par
    init_state()\par
    sidebar()\par
    header()\par
    highscores_view()\par
\par
    st.markdown("---")\par
    top_cols = st.columns([1, 1])\par
    if not st.session_state.running:\par
        top_cols[0].button("\f2\u9654?\u-497?\f3  \f0 Spiel starten", on_click=start_game, type="primary", use_container_width=True)\par
    else:\par
        top_cols[0].button("\f2\u9208?\u-497?\f3  \f0 Beenden (ohne Highscore)", on_click=lambda: st.session_state.update(running=False), use_container_width=True)\par
    top_cols[1].button("\f5\u-10180?\u-8250?\f3  \f0 Highscores", on_click=lambda: st.session_state.update(show_highscores=True), use_container_width=True)\par
\par
    game_area()\par
    st.markdown("---")\par
    achievements_view()\par
\par
\par
if __name__ == "__main__":\par
    main()\lang7\par
}
 