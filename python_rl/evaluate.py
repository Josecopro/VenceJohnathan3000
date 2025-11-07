"""
Evaluation script to test the trained RL agent against the alpha-beta agent.
"""

import argparse
from pathlib import Path
import numpy as np

from stable_baselines3 import DQN, PPO

from boop_wrapper import BoopGame, BoopAgent
from boop_env import BoopEnv


def play_game(rl_model, opponent_agent=None, render=True, max_moves=100):
    """
    Play a single game between RL agent and opponent.

    Args:
        rl_model: Trained RL model
        opponent_agent: Alpha-beta agent (None for no opponent)
        render: Whether to render the game
        max_moves: Maximum moves before declaring draw

    Returns:
        winner (0=draw, 1=RL wins, 2=opponent wins)
    """
    env = BoopEnv(
        render_mode="human" if render else None,
        opponent_agent=opponent_agent,
        use_alpha_beta_reward=True,
    )

    obs, info = env.reset()
    move_count = 0

    if render:
        env.render()

    while move_count < max_moves:
        # RL agent's turn
        action, _states = rl_model.predict(obs, deterministic=True)
        obs, reward, terminated, truncated, info = env.step(action)

        move_count += 1

        if render:
            row, col, piece_type = env._action_to_move(action)
            print(f"\nRL Agent plays: ({row}, {col}, {'Gatito' if piece_type == 1 else 'Gato'})")
            env.render()

        if terminated or truncated:
            break

    winner = env.game.get_winner()
    env.close()

    return winner


def evaluate_agent(
    model_path, algorithm="dqn", n_games=10, use_opponent=True, render=False
):
    """
    Evaluate the trained agent.

    Args:
        model_path: Path to saved model
        algorithm: 'dqn' or 'ppo'
        n_games: Number of games to play
        use_opponent: Use alpha-beta opponent
        render: Render games

    Returns:
        Dictionary with statistics
    """
    # Load model
    if algorithm.lower() == "dqn":
        model = DQN.load(model_path)
    elif algorithm.lower() == "ppo":
        model = PPO.load(model_path)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    print(f"Loaded model from: {model_path}")
    print(f"Evaluating over {n_games} games...")
    print("-" * 50)

    # Create opponent if needed
    opponent_agent = BoopAgent(player_num=2) if use_opponent else None

    # Play games
    results = {"rl_wins": 0, "opponent_wins": 0, "draws": 0}

    for game_num in range(n_games):
        print(f"\n{'='*50}")
        print(f"Game {game_num + 1}/{n_games}")
        print(f"{'='*50}")

        winner = play_game(model, opponent_agent, render=render)

        if winner == 1:
            results["rl_wins"] += 1
            print("✅ RL Agent WINS!")
        elif winner == 2:
            results["opponent_wins"] += 1
            print("❌ Opponent WINS!")
        else:
            results["draws"] += 1
            print("🤝 DRAW!")

    # Print statistics
    print("\n" + "=" * 50)
    print("EVALUATION RESULTS")
    print("=" * 50)
    print(f"Total games: {n_games}")
    print(f"RL Agent wins: {results['rl_wins']} ({results['rl_wins']/n_games*100:.1f}%)")
    print(
        f"Opponent wins: {results['opponent_wins']} ({results['opponent_wins']/n_games*100:.1f}%)"
    )
    print(f"Draws: {results['draws']} ({results['draws']/n_games*100:.1f}%)")
    print("=" * 50)

    return results


def compare_with_alpha_beta(model_path, algorithm="dqn"):
    """
    Compare RL agent decisions with alpha-beta agent decisions.
    Shows how the RL agent's move selection compares to alpha-beta scores.
    """
    # Load RL model
    if algorithm.lower() == "dqn":
        rl_model = DQN.load(model_path)
    elif algorithm.lower() == "ppo":
        rl_model = PPO.load(model_path)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    print(f"Comparing RL agent with alpha-beta agent...")
    print("-" * 50)

    # Create game and agents
    game = BoopGame()
    game.reset()
    alpha_beta_agent = BoopAgent(player_num=1)

    # Create environment for RL agent
    env = BoopEnv(render_mode="human", opponent_agent=None, use_alpha_beta_reward=True)
    obs, _ = env.reset()

    # Get RL agent's choice
    rl_action, _ = rl_model.predict(obs, deterministic=True)
    rl_row, rl_col, rl_piece_type = env._action_to_move(rl_action)

    # Get alpha-beta agent's choice
    ab_row, ab_col, ab_piece_type, ab_score = alpha_beta_agent.get_best_move(depth=4)

    # Get alpha-beta score for RL agent's move
    rl_ab_score = game.evaluate_move_score(rl_row, rl_col, rl_piece_type, 1)

    print("\nGame State:")
    env.render()

    print("\n" + "=" * 50)
    print("MOVE COMPARISON")
    print("=" * 50)
    print(f"\nRL Agent choice:")
    print(f"  Position: ({rl_row}, {rl_col})")
    print(f"  Piece: {'Gatito' if rl_piece_type == 1 else 'Gato'}")
    print(f"  Alpha-Beta score for this move: {rl_ab_score}")

    print(f"\nAlpha-Beta Agent choice:")
    print(f"  Position: ({ab_row}, {ab_col})")
    print(f"  Piece: {'Gatito' if ab_piece_type == 1 else 'Gato'}")
    print(f"  Alpha-Beta score: {ab_score}")

    print(f"\nScore difference: {abs(rl_ab_score - ab_score)}")

    if (rl_row, rl_col, rl_piece_type) == (ab_row, ab_col, ab_piece_type):
        print("✅ RL agent chose the SAME move as alpha-beta!")
    else:
        print("⚠️  RL agent chose a DIFFERENT move from alpha-beta")
        efficiency = (rl_ab_score / ab_score * 100) if ab_score != 0 else 0
        print(f"   Move efficiency: {efficiency:.1f}%")

    print("=" * 50)

    env.close()


def main():
    parser = argparse.ArgumentParser(description="Evaluate trained RL agent for Boop")
    parser.add_argument(
        "model_path", type=str, help="Path to trained model (.zip file)"
    )
    parser.add_argument(
        "--algorithm",
        type=str,
        default="dqn",
        choices=["dqn", "ppo"],
        help="RL algorithm used",
    )
    parser.add_argument(
        "--n-games", type=int, default=10, help="Number of games to evaluate"
    )
    parser.add_argument(
        "--no-opponent",
        action="store_true",
        help="Don't use alpha-beta opponent",
    )
    parser.add_argument(
        "--render", action="store_true", help="Render games during evaluation"
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Compare RL agent decisions with alpha-beta agent",
    )

    args = parser.parse_args()

    if args.compare:
        compare_with_alpha_beta(args.model_path, args.algorithm)
    else:
        evaluate_agent(
            args.model_path,
            args.algorithm,
            args.n_games,
            use_opponent=not args.no_opponent,
            render=args.render,
        )


if __name__ == "__main__":
    main()
