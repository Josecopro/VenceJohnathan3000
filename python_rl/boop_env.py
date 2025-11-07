"""
Gymnasium environment for the Boop board game.
"""

import gymnasium as gym
from gymnasium import spaces
import numpy as np
from typing import Optional, Tuple, Dict, Any

from boop_wrapper import BoopGame, BoopAgent


class BoopEnv(gym.Env):
    """
    Gymnasium environment for Boop game.

    Observation space:
        - Board state: 6x6 grid with values:
          0=empty, 1=p1_gatito, 2=p1_gato, -1=p2_gatito, -2=p2_gato
        - Player resources: [p1_gatitos, p1_gatos, p2_gatitos, p2_gatos]
        - Current player: 1 or 2

    Action space:
        - Discrete: action_id in range [0, 72)
          action_id = row * 12 + col * 2 + piece_type_index
          where piece_type_index: 0=GATITO, 1=GATO
    """

    metadata = {"render_modes": ["human", "ansi"], "render_fps": 1}

    def __init__(
        self,
        render_mode: Optional[str] = None,
        opponent_agent: Optional[BoopAgent] = None,
        use_alpha_beta_reward: bool = True,
    ):
        super().__init__()

        self.render_mode = render_mode
        self.game = BoopGame()
        self.opponent_agent = opponent_agent
        self.use_alpha_beta_reward = use_alpha_beta_reward

        # Observation space: board (6x6) + resources (4) + current_player (1)
        # Flatten to 1D array of size 6*6 + 4 + 1 = 41
        self.observation_space = spaces.Box(
            low=-2, high=8, shape=(41,), dtype=np.float32
        )

        # Action space: 6 rows * 6 cols * 2 piece_types = 72 possible actions
        self.action_space = spaces.Discrete(72)

        self.current_player_is_training = True  # Player 1 is the RL agent

    def _get_obs(self) -> np.ndarray:
        """Get current observation."""
        board = self.game.get_board_state().flatten()
        p1_gatitos, p1_gatos = self.game.get_player_resources(1)
        p2_gatitos, p2_gatos = self.game.get_player_resources(2)
        current_player = self.game.get_current_player()

        obs = np.concatenate(
            [
                board,
                np.array([p1_gatitos, p1_gatos, p2_gatitos, p2_gatos, current_player]),
            ]
        ).astype(np.float32)

        return obs

    def _get_info(self) -> Dict[str, Any]:
        """Get additional information."""
        return {
            "current_player": self.game.get_current_player(),
            "is_game_over": self.game.is_game_over(),
            "winner": self.game.get_winner(),
        }

    def _action_to_move(self, action: int) -> Tuple[int, int, int]:
        """Convert action ID to (row, col, piece_type)."""
        piece_type_idx = action % 2
        action //= 2
        col = action % 6
        row = action // 6

        piece_type = 1 if piece_type_idx == 0 else 2  # 1=GATITO, 2=GATO
        return row, col, piece_type

    def _move_to_action(self, row: int, col: int, piece_type: int) -> int:
        """Convert (row, col, piece_type) to action ID."""
        piece_type_idx = 0 if piece_type == 1 else 1
        return row * 12 + col * 2 + piece_type_idx

    def _is_valid_action(self, action: int) -> bool:
        """Check if action is valid in current state."""
        row, col, piece_type = self._action_to_move(action)
        board = self.game.get_board_state()

        # Check if cell is empty
        if board[row, col] != 0:
            return False

        # Check if player has resources
        current_player = self.game.get_current_player()
        gatitos, gatos = self.game.get_player_resources(current_player)

        if piece_type == 1 and gatitos <= 0:
            return False
        if piece_type == 2 and gatos <= 0:
            return False

        return True

    def reset(
        self, seed: Optional[int] = None, options: Optional[Dict] = None
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Reset the environment."""
        super().reset(seed=seed)
        self.game.reset()
        self.current_player_is_training = True

        observation = self._get_obs()
        info = self._get_info()

        return observation, info

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        """
        Execute one step in the environment.

        Returns:
            observation, reward, terminated, truncated, info
        """
        current_player = self.game.get_current_player()

        # Check if action is valid
        if not self._is_valid_action(action):
            # Invalid move - penalize heavily
            return self._get_obs(), -10.0, False, False, self._get_info()

        row, col, piece_type = self._action_to_move(action)

        # Get alpha-beta score before making move (for reward calculation)
        alpha_beta_score = 0
        if self.use_alpha_beta_reward:
            alpha_beta_score = self.game.evaluate_move_score(
                row, col, piece_type, current_player
            )

        # Make the move
        success = self.game.make_move(row, col, piece_type)

        if not success:
            # Move failed - penalize
            return self._get_obs(), -10.0, False, False, self._get_info()

        # Calculate reward
        reward = self._calculate_reward(alpha_beta_score)

        # Check if game is over
        terminated = self.game.is_game_over()
        truncated = False

        # If game not over and opponent exists, let opponent play
        if not terminated and self.opponent_agent is not None:
            self._opponent_move()
            terminated = self.game.is_game_over()

        observation = self._get_obs()
        info = self._get_info()

        return observation, reward, terminated, truncated, info

    def _calculate_reward(self, alpha_beta_score: int) -> float:
        """
        Calculate reward for the move.
        Uses alpha-beta score as a measure of move quality.
        """
        reward = 0.0

        # Base reward from alpha-beta evaluation
        if self.use_alpha_beta_reward:
            reward += alpha_beta_score / 10.0  # Normalize

        # Check game outcome
        if self.game.is_game_over():
            winner = self.game.get_winner()
            if winner == 1:  # RL agent wins (player 1)
                reward += 100.0
            elif winner == 2:  # Opponent wins
                reward -= 100.0

        return reward

    def _opponent_move(self):
        """Let the opponent make a move."""
        if self.opponent_agent is None:
            return

        row, col, piece_type, score = self.opponent_agent.get_best_move(depth=4)
        self.game.make_move(row, col, piece_type)

    def render(self):
        """Render the environment."""
        if self.render_mode is None:
            return

        board = self.game.get_board_state()
        print("\n" + "=" * 30)
        print(f"Current Player: {self.game.get_current_player()}")
        p1_g, p1_G = self.game.get_player_resources(1)
        p2_g, p2_G = self.game.get_player_resources(2)
        print(f"Player 1: {p1_g} gatitos, {p1_G} gatos")
        print(f"Player 2: {p2_g} gatitos, {p2_G} gatos")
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

        if self.game.is_game_over():
            winner = self.game.get_winner()
            if winner == 1:
                print("\n🎉 Player 1 (RL Agent) WINS!")
            elif winner == 2:
                print("\n🤖 Player 2 (Opponent) WINS!")
            else:
                print("\n🤝 DRAW!")
        print("=" * 30)

    def close(self):
        """Clean up resources."""
        pass


def make_boop_env(use_opponent: bool = True, use_alpha_beta_reward: bool = True):
    """
    Factory function to create a Boop environment.

    Args:
        use_opponent: If True, Player 2 will be controlled by alpha-beta agent
        use_alpha_beta_reward: If True, use alpha-beta scores for reward shaping
    """
    opponent_agent = BoopAgent(player_num=2) if use_opponent else None
    return BoopEnv(
        render_mode=None,
        opponent_agent=opponent_agent,
        use_alpha_beta_reward=use_alpha_beta_reward,
    )
