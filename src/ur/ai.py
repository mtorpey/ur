import copy
import math

from ur import gamestate


class AIPlayer:
    """A single player for Ur.

    The game is totally Markov and the AI has no memory, so an AI player stores
    nothing at the moment.
    """

    def get_move(self, game_state: gamestate.GameState, depth: int = 3) -> int | None:
        """Return the move chosen by the AI for the current player.

        Args:
            game_state: Game state for which the next move is being chosen.
            depth: How deep to explore the game tree in the expectiminimax search.

        Returns:
            The chosen move as an int describing the path position to move from,
            or None if no move is available.
        """
        move, _ = self.get_best_move_and_value(game_state, depth)
        return move

    def get_best_move_and_value(
        self, game_state: gamestate.GameState, depth: int
    ) -> tuple[int | None, float]:
        """Return the move chosen by the AI, and its expected value.

        Args:
            game_state: Game state for which the next move is being chosen.
            depth: How deep to explore the game tree in the expectiminimax search.

        Returns:
            The chosen move as described in get_move, and the expected value of
            the resulting position, as a float where 0 represents certainty of
            P0 winning and 1 represents certainty of P1 winning.
        """
        player_no = game_state.get_current_player()
        roll_value = game_state.get_current_roll_value()

        legal_moves = game_state.get_legal_moves(player_no, roll_value)
        if not legal_moves:
            try_state = copy.deepcopy(game_state)
            try_state.send_move(None)
            return (None, self.evaluate_gamestate(try_state, depth))

        move_values = []
        for move in legal_moves:
            try_state = copy.deepcopy(game_state)
            try_state.send_move(move)
            move_values.append(self.evaluate_gamestate(try_state, depth))

        best_value = max(move_values) if player_no == 1 else min(move_values)
        move = legal_moves[move_values.index(best_value)]
        return (move, best_value)

    def evaluate_gamestate(self, state: gamestate.GameState, depth: int) -> float:
        """Return the value of the game state, between 0=P0wins and 1=P1wins."""
        if state.is_game_finished():
            winner = state.get_winner()
            assert winner is not None
            return winner

        nr_dice = state.get_nr_dice()

        if depth == 0:
            # get remaining pips for each player
            start_pips = state.get_nr_stones() * state.get_path_length()
            progress = [
                state.get_home(p) * state.get_path_length() + sum(state.get_stones(p))
                for p in [0, 1]
            ]
            pips = [start_pips - progress[p] for p in [0, 1]]

            # check for a player having already won
            if pips[0] <= 0:
                return 0
            elif pips[1] <= 0:
                return 1

            # advantage for current player
            exp_roll = (
                sum(
                    state.get_roll_value(i) * math.comb(nr_dice, i)
                    for i in range(nr_dice + 1)
                )
                / 2**nr_dice
            )
            pips[state.get_current_player()] -= exp_roll / 2

            if pips[0] < pips[1]:  # P0 winning
                return pips[0] / pips[1] / 2
            else:  # P1 winning
                return 1 - pips[1] / pips[0] / 2

        # go one level deeper for each possible roll
        assert depth > 0
        total = 0.0
        for roll in range(nr_dice + 1):
            try_state = state.force_current_roll(roll)
            _, value = self.get_best_move_and_value(try_state, depth=depth - 1)
            total += value * math.comb(nr_dice, roll)
        return total / 2**nr_dice
