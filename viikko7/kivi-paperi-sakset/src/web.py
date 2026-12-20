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
    player_score = opponent_score = match_winner = None
    last_round = None
    if game is not None:
        judge = game["judge"]
        if game["switched"]:
            player_score, opponent_score = judge.tokan_pisteet, judge.ekan_pisteet
        else:
            player_score, opponent_score = judge.ekan_pisteet, judge.tokan_pisteet

        if game["finished"] and judge.peli_paattynyt():
            winner_is_player = (judge.voittaja() == 2) if game["switched"] else (judge.voittaja() == 1)
            match_winner = "Sinä voitit pelin!" if winner_is_player else "Vastustaja voitti pelin."

        if game["rounds"]:
            last_round = game["rounds"][-1]
            winner_side = last_round["winner_side"]
            if winner_side == 0:
                last_round = {**last_round, "outcome": "Tasapeli"}
            else:
                player_won = (winner_side == 2) if game["switched"] else (winner_side == 1)
                outcome = "Voitit kierroksen!" if player_won else "Vastustaja voitti kierroksen."
                last_round = {**last_round, "outcome": outcome}

    return render_template(
        "index.html",
        modes=GAME_MODES,
        game=game,
        moves=MOVES,
        player_score=player_score,
        opponent_score=opponent_score,
        match_winner=match_winner,
        last_round=last_round,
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
        "switched": False,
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
    before_player_score = judge.tokan_pisteet if game["switched"] else judge.ekan_pisteet
    before_opponent_score = judge.ekan_pisteet if game["switched"] else judge.tokan_pisteet
    if game["switched"]:
        judge.kirjaa_siirto(second_move, first_move)
    else:
        judge.kirjaa_siirto(first_move, second_move)

    after_player_score = judge.tokan_pisteet if game["switched"] else judge.ekan_pisteet
    after_opponent_score = judge.ekan_pisteet if game["switched"] else judge.tokan_pisteet
    if after_player_score > before_player_score:
        winner_side = 2 if game["switched"] else 1
    elif after_opponent_score > before_opponent_score:
        winner_side = 1 if game["switched"] else 2
    else:
        winner_side = 0

    game["rounds"].append(
        {"first": first_move, "second": second_move, "winner_side": winner_side}
    )
    if judge.peli_paattynyt():
        game["finished"] = True
    return redirect(url_for("index"))


@app.post("/switch-sides")
def switch_sides():
    game = current_game()
    if game is not None and not game["finished"]:
        game["switched"] = not game["switched"]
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
