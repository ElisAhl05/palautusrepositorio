"""Robot Framework keywords for testing the Flask app without a live server."""

import sys
from pathlib import Path

from robot.api import logger

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import web  # noqa: E402


class WebAppLibrary:
    """Drive the web app through Flask's real request test client."""

    ROBOT_LIBRARY_SCOPE = "TEST"

    def __init__(self):
        self.client = None
        self.page = ""

    def open_application(self):
        web.app.config.update(TESTING=True)
        web.games.clear()
        self.client = web.app.test_client()
        self.page = self.client.get("/").get_data(as_text=True)

    def start_game(self, mode):
        response = self.client.post(
            "/new-game", data={"mode": mode}, follow_redirects=True
        )
        self._remember_page(response)

    def play_round(self, move, opponent_move=None):
        data = {"move": move}
        if opponent_move is not None:
            data["opponent_move"] = opponent_move
        response = self.client.post("/play", data=data, follow_redirects=True)
        self._remember_page(response)

    def reset_game(self):
        response = self.client.post("/reset", follow_redirects=True)
        self._remember_page(response)

    def switch_sides(self):
        response = self.client.post("/switch-sides", follow_redirects=True)
        self._remember_page(response)

    def page_should_contain(self, expected):
        if expected not in self.page:
            raise AssertionError(f"Expected page to contain {expected!r}")

    def score_should_be(self, first_player, second_player, ties):
        with self.client.session_transaction() as browser_session:
            game_id = browser_session.get("game_id")
        if game_id not in web.games:
            raise AssertionError("There is no active game to check")

        judge = web.games[game_id]["judge"]
        if web.games[game_id]["switched"]:
            actual = (judge.tokan_pisteet, judge.ekan_pisteet, judge.tasapelit)
        else:
            actual = (judge.ekan_pisteet, judge.tokan_pisteet, judge.tasapelit)
        expected = (int(first_player), int(second_player), int(ties))
        if actual != expected:
            raise AssertionError(f"Expected score {expected}, got {actual}")

    def game_should_be_finished(self):
        game = self._current_game()
        if not game["finished"]:
            raise AssertionError("Expected the game to be finished")

    def game_should_not_be_finished(self):
        game = self._current_game()
        if game["finished"]:
            raise AssertionError("Expected the game to continue")

    def _current_game(self):
        with self.client.session_transaction() as browser_session:
            game_id = browser_session.get("game_id")
        game = web.games.get(game_id)
        if game is None:
            raise AssertionError("There is no active game")
        return game

    def _remember_page(self, response):
        if response.status_code >= 400:
            logger.error(response.get_data(as_text=True))
            raise AssertionError(f"Request failed with HTTP {response.status_code}")
        self.page = response.get_data(as_text=True)
