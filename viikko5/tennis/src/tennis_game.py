class TennisGame:
    def __init__(self, player1_name, player2_name):
        self.player_names = [player1_name, player2_name]
        self.player_scores = [0, 0]
        self.score_names = ["Love", "Fifteen", "Thirty", "Forty"]

    def won_point(self, player_name):
        if player_name not in self.player_names:
            raise ValueError(f"Unknown player: {player_name}")

        self.player_scores[self.player_names.index(player_name)] += 1

    def get_score(self):
        if self.player_scores[0] == self.player_scores[1]:
            if self.player_scores[0] < 3:
                return self.score_names[self.player_scores[0]] + "-All"
            return "Deuce"
        
        elif self.player_scores[0] >= 4 or self.player_scores[1] >= 4:
            minus_result = self.player_scores[0] - self.player_scores[1]
            if abs(minus_result) == 1:
                return "Advantage " + self.player_names[0 if minus_result == 1 else 1]
            else:
                return "Win for " + self.player_names[0 if minus_result > 0 else 1]
        
        return self.score_names[self.player_scores[0]] + "-" + self.score_names[self.player_scores[1]]
