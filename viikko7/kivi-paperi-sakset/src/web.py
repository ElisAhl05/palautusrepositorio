"""Flask web interface for the existing rock-paper-scissors game."""

import os
import secrets
from uuid import uuid4

from flask import Flask, abort, redirect, render_template, request, session, url_for

import GameObject
from tuomari import Tuomari


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

MOVES = {"k": "Kivi", "p": "Paperi", "s": "Sakset"}
GAME_MODES = {
    "pvp": ("Pelaaja vastaan pelaaja", GameObject.kps_pelaaja_vs_pelaaja.KPSPelaajaVsPelaaja),
    "ai": ("Tekoälyä vastaan", GameObject.kps_tekoaly.KPSTekoaly),
    "improved-ai": (
        "Parannettua tekoälyä vastaan",
        GameObject.kps_parempi_tekoaly.KPSParempiTekoaly,
    ),
}

# The signed browser session stores only an ID; game objects and AI memory stay
# server-side because Flask's default session cookie cannot hold Python objects.
games = {}


def current_game():
    game_id = session.get("game_id")
    game = games.get(game_id)
    if game is None:
        session.pop("game_id", None)
    return game


@app.get("/")
def index():
    game = current_game()
    return render_template(
        "index.html",
        modes=GAME_MODES,
        game=game,
        moves=MOVES,
        error=session.pop("error", None),
    )


@app.post("/new-game")
def new_game():
    mode = request.form.get("mode")
    if mode not in GAME_MODES:
        abort(400, "Tuntematon pelimuoto")

    old_game_id = session.get("game_id")
    if old_game_id:
        games.pop(old_game_id, None)

    game_id = str(uuid4())
    mode_name, opponent_factory = GAME_MODES[mode]
    games[game_id] = {
        "mode": mode,
        "mode_name": mode_name,
        "opponent": opponent_factory(),
        "judge": Tuomari(),
        "rounds": [],
        "finished": False,
    }
    session["game_id"] = game_id
    return redirect(url_for("index"))


@app.post("/play")
def play():
    game = current_game()
    if game is None:
        return redirect(url_for("index"))
    if game["finished"]:
        return redirect(url_for("index"))

    first_move = request.form.get("move")
    second_move = request.form.get("opponent_move") if game["mode"] == "pvp" else None
    if first_move not in MOVES or (game["mode"] == "pvp" and second_move not in MOVES):
        game["finished"] = True
        session["error"] = "Virheellinen siirto päätti pelin. Aloita uusi peli."
        return redirect(url_for("index"))

    if game["mode"] != "pvp":
        # Reuse the mode's existing opponent implementation and AI state.
        second_move = game["opponent"]._toisen_siirto(first_move)

    judge = game["judge"]
    before = (judge.ekan_pisteet, judge.tokan_pisteet, judge.tasapelit)
    judge.kirjaa_siirto(first_move, second_move)
    after = (judge.ekan_pisteet, judge.tokan_pisteet, judge.tasapelit)
    if after[2] > before[2]:
        outcome = "Tasapeli"
    elif after[0] > before[0]:
        outcome = "Voitit kierroksen!"
    else:
        outcome = "Vastustaja voitti kierroksen."

    game["rounds"].append(
        {"first": first_move, "second": second_move, "outcome": outcome}
    )
    if judge.peli_paattynyt():
        game["finished"] = True
        game["winner"] = (
            "Sinä voitit pelin!"
            if judge.voittaja() == 1
            else "Vastustaja voitti pelin."
        )
    return redirect(url_for("index"))


@app.post("/reset")
def reset():
    game_id = session.pop("game_id", None)
    if game_id:
        games.pop(game_id, None)
    session.pop("error", None)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
