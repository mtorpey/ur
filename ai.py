from random import choice

class AIPlayer:
    # Ur is totally Markov, so an AI player stores nothing at the moment
    #def __init__(self):

    def get_move(self, game_state, player_no = None, roll_value = None):
        if player_no == None:
            player_no = game_state.get_current_player()
        if roll_value == None:
            roll_value = game_state.get_current_roll_value()

        legal_moves = game_state.get_legal_moves(player_no, roll_value)
        if not legal_moves:
            return None

        return choice(legal_moves)
