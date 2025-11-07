"""
Interactive console interface to play Boop game.
Supports: Human vs Human, Human vs Alpha-Beta, Human vs RL, Alpha-Beta vs RL
"""

import argparse
from pathlib import Path

from stable_baselines3 import DQN, PPO

from boop_wrapper import BoopGame, BoopAgent
from boop_env import BoopEnv


class ConsolePlayer:
    """Human player via console input."""

    def __init__(self, player_num):
        self.player_num = player_num

    def get_move(self, game):
        """Get move from human player."""
        while True:
            try:
                print(f"\nPlayer {self.player_num}, enter your move:")
                print("Format: row,col,type (e.g., 2,3,g for gatito or 2,3,G for gato)")
                move_input = input("Your move: ").strip()

                parts = move_input.split(",")
                if len(parts) != 3:
                    print("Invalid format. Use: row,col,type")
                    continue

                row = int(parts[0].strip())
                col = int(parts[1].strip())
                piece_type_str = parts[2].strip().lower()

                if piece_type_str == "g":
                    piece_type = 1  # GATITO
                elif piece_type_str == "G":
                    piece_type = 2  # GATO
                else:
                    print("Invalid piece type. Use 'g' for gatito or 'G' for gato")
                    continue

                # Validate position
                if not (0 <= row < 6 and 0 <= col < 6):
                    print("Invalid position. Row and col must be 0-5")
                    continue

                # Check if cell is empty
                if game.get_piece(row, col) != 0:
                    print("That position is already occupied!")
                    continue

                # Check resources
                gatitos, gatos = game.get_player_resources(self.player_num)
                if piece_type == 1 and gatitos <= 0:
                    print("You don't have any gatitos available!")
                    continue
                if piece_type == 2 and gatos <= 0:
                    print("You don't have any gatos available!")
                    continue

                return row, col, piece_type

            except ValueError:
                print("Invalid input. Please try again.")
            except KeyboardInterrupt:
                print("\nGame interrupted.")
                exit(0)


class AlphaBetaPlayer:
    """Alpha-beta pruning agent."""

    def __init__(self, player_num, depth=4):
        self.player_num = player_num
        self.depth = depth
        self.agent = BoopAgent(player_num)

    def get_move(self, game):
        """Get move from alpha-beta agent."""
        print(f"\n🤖 Alpha-Beta Agent (Player {self.player_num}) is thinking...")
        row, col, piece_type, score = self.agent.get_best_move(self.depth)
        print(
            f"Alpha-Beta chose: ({row}, {col}, {'Gatito' if piece_type == 1 else 'Gato'}) [Score: {score}]"
        )
        return row, col, piece_type


class RLPlayer:
    """Reinforcement learning agent."""

    def __init__(self, player_num, model_path, algorithm="dqn"):
        self.player_num = player_num
        self.model_path = model_path

        # Load model
        if algorithm.lower() == "dqn":
            self.model = DQN.load(model_path)
        elif algorithm.lower() == "ppo":
            self.model = PPO.load(model_path)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

        # Create a temporary environment for observation conversion
        self.temp_env = BoopEnv(render_mode=None, opponent_agent=None)

    def get_move(self, game):
        """Get move from RL agent."""
        print(f"\n🧠 RL Agent (Player {self.player_num}) is thinking...")

        # Get observation
        self.temp_env.game = game  # Use current game state
        obs = self.temp_env._get_obs()

        # Get action from model
        action, _ = self.model.predict(obs, deterministic=True)
        row, col, piece_type = self.temp_env._action_to_move(action)

        # Get alpha-beta score for comparison
        ab_score = game.evaluate_move_score(row, col, piece_type, self.player_num)

        print(
            f"RL Agent chose: ({row}, {col}, {'Gatito' if piece_type == 1 else 'Gato'}) [Alpha-Beta Score: {ab_score}]"
        )
        return row, col, piece_type


def print_board(game):
    """Print the game board."""
    board = game.get_board_state()

    print("\n" + "=" * 30)
    print(f"Current Player: {game.get_current_player()}")
    p1_g, p1_G = game.get_player_resources(1)
    p2_g, p2_G = game.get_player_resources(2)
    print(f"Player 1 (orange): {p1_g} gatitos, {p1_G} gatos")
    print(f"Player 2 (gray): {p2_g} gatitos, {p2_G} gatos")
    print("=" * 30)

    # Print column numbers
    print("  ", end="")
    for col in range(6):
        print(f" {col} ", end="")
    print()

    # Print board
    symbols = {0: ".", 1: "o", 2: "O", -1: "x", -2: "X"}
    for row in range(6):
        print(f"{row} ", end="")
        for col in range(6):
            piece = board[row, col]
            print(f" {symbols.get(piece, '?')} ", end="")
        print()
    print("=" * 30)


def play_interactive(player1_type, player2_type, model1_path=None, model2_path=None):
    """
    Play an interactive game.

    Args:
        player1_type: 'human', 'alphabeta', or 'rl'
        player2_type: 'human', 'alphabeta', or 'rl'
        model1_path: Path to RL model for player 1 (if RL)
        model2_path: Path to RL model for player 2 (if RL)
    """
    # Create game
    game = BoopGame()
    game.reset()

    # Create players
    players = {}

    for player_num, player_type, model_path in [
        (1, player1_type, model1_path),
        (2, player2_type, model2_path),
    ]:
        if player_type == "human":
            players[player_num] = ConsolePlayer(player_num)
        elif player_type == "alphabeta":
            players[player_num] = AlphaBetaPlayer(player_num, depth=4)
        elif player_type == "rl":
            if not model_path:
                raise ValueError(f"Model path required for RL player {player_num}")
            players[player_num] = RLPlayer(player_num, model_path)
        else:
            raise ValueError(f"Unknown player type: {player_type}")

    print("\n" + "=" * 50)
    print("BOOP GAME - INTERACTIVE MODE")
    print("=" * 50)
    print(f"Player 1 (orange): {player1_type.upper()}")
    print(f"Player 2 (gray): {player2_type.upper()}")
    print("=" * 50)

    # Game loop
    move_count = 0
    max_moves = 200

    while not game.is_game_over() and move_count < max_moves:
        print_board(game)

        current_player = game.get_current_player()
        player = players[current_player]

        # Get move
        row, col, piece_type = player.get_move(game)

        # Make move
        success = game.make_move(row, col, piece_type)

        if not success:
            print("⚠️  Invalid move! Try again.")
            continue

        move_count += 1

    # Game over
    print_board(game)

    print("\n" + "=" * 50)
    print("GAME OVER!")
    print("=" * 50)

    winner = game.get_winner()
    if winner == 1:
        print("🎉 Player 1 (orange) WINS!")
    elif winner == 2:
        print("🎉 Player 2 (gray) WINS!")
    else:
        print("🤝 DRAW!")

    print("=" * 50)


def main():
    parser = argparse.ArgumentParser(
        description="Play Boop game via console interface"
    )
    parser.add_argument(
        "--player1",
        type=str,
        default="human",
        choices=["human", "alphabeta", "rl"],
        help="Player 1 type",
    )
    parser.add_argument(
        "--player2",
        type=str,
        default="alphabeta",
        choices=["human", "alphabeta", "rl"],
        help="Player 2 type",
    )
    parser.add_argument(
        "--model1", type=str, default=None, help="Path to RL model for player 1"
    )
    parser.add_argument(
        "--model2", type=str, default=None, help="Path to RL model for player 2"
    )

    args = parser.parse_args()

    play_interactive(args.player1, args.player2, args.model1, args.model2)


if __name__ == "__main__":
    main()
