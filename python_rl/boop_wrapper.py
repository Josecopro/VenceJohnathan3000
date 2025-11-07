"""
Python wrapper for the C++ Boop game library.
Provides ctypes interface to interact with the game engine.
"""

import ctypes
import numpy as np
from pathlib import Path

# Find the library
lib_path = Path(__file__).parent.parent / "lib" / "libboop.so"

if not lib_path.exists():
    raise RuntimeError(f"libboop.so not found at {lib_path}. Please build it with 'make libboop'")

# Load the shared library
_lib = ctypes.CDLL(str(lib_path))

# Define function signatures
_lib.createGame.restype = ctypes.c_void_p
_lib.destroyGame.argtypes = [ctypes.c_void_p]
_lib.resetGame.argtypes = [ctypes.c_void_p]

_lib.getBoardSize.restype = ctypes.c_int
_lib.getPiece.argtypes = [ctypes.c_int, ctypes.c_int]
_lib.getPiece.restype = ctypes.c_int

_lib.isGameOver.restype = ctypes.c_bool
_lib.getWinner.restype = ctypes.c_int
_lib.getCurrentPlayer.restype = ctypes.c_int

_lib.getPlayer1Gatitos.restype = ctypes.c_int
_lib.getPlayer1Gatos.restype = ctypes.c_int
_lib.getPlayer2Gatitos.restype = ctypes.c_int
_lib.getPlayer2Gatos.restype = ctypes.c_int

_lib.makeMove.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
_lib.makeMove.restype = ctypes.c_bool

_lib.getBoardState.argtypes = [ctypes.POINTER(ctypes.c_int)]

_lib.createAgent.argtypes = [ctypes.c_int]
_lib.createAgent.restype = ctypes.c_void_p
_lib.destroyAgent.argtypes = [ctypes.c_void_p]

_lib.getAgentMove.argtypes = [
    ctypes.c_void_p,
    ctypes.c_int,
    ctypes.POINTER(ctypes.c_int),
    ctypes.POINTER(ctypes.c_int),
    ctypes.POINTER(ctypes.c_int),
    ctypes.POINTER(ctypes.c_int),
]

_lib.evaluateMoveScore.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
_lib.evaluateMoveScore.restype = ctypes.c_int


class BoopGame:
    """Python wrapper for the C++ Boop game."""

    PIECE_EMPTY = 0
    PIECE_P1_GATITO = 1
    PIECE_P1_GATO = 2
    PIECE_P2_GATITO = -1
    PIECE_P2_GATO = -2

    PIECE_GATITO = 1
    PIECE_GATO = 2

    def __init__(self):
        self.game = _lib.createGame()
        self.board_size = _lib.getBoardSize()

    def __del__(self):
        if hasattr(self, "game"):
            _lib.destroyGame(self.game)

    def reset(self):
        """Reset the game to initial state."""
        _lib.resetGame(self.game)

    def get_piece(self, row, col):
        """Get piece at position (row, col)."""
        return _lib.getPiece(row, col)

    def is_game_over(self):
        """Check if game is over."""
        return _lib.isGameOver()

    def get_winner(self):
        """Get winner: 0=none, 1=player1, 2=player2."""
        return _lib.getWinner()

    def get_current_player(self):
        """Get current player: 1 or 2."""
        return _lib.getCurrentPlayer()

    def get_player_resources(self, player_num):
        """Get (gatitos, gatos) available for player."""
        if player_num == 1:
            return _lib.getPlayer1Gatitos(), _lib.getPlayer1Gatos()
        else:
            return _lib.getPlayer2Gatitos(), _lib.getPlayer2Gatos()

    def make_move(self, row, col, piece_type):
        """
        Make a move.
        piece_type: 1=GATITO, 2=GATO
        Returns True if move was successful.
        """
        return _lib.makeMove(row, col, piece_type)

    def get_board_state(self):
        """Get board state as 6x6 numpy array."""
        board_array = (ctypes.c_int * 36)()
        _lib.getBoardState(board_array)
        return np.array(board_array).reshape(6, 6)

    def get_legal_moves(self):
        """Get list of legal moves (row, col, piece_type)."""
        moves = []
        board = self.get_board_state()
        current_player = self.get_current_player()
        gatitos, gatos = self.get_player_resources(current_player)

        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row, col] == 0:  # Empty cell
                    if gatitos > 0:
                        moves.append((row, col, self.PIECE_GATITO))
                    if gatos > 0:
                        moves.append((row, col, self.PIECE_GATO))
        return moves

    def evaluate_move_score(self, row, col, piece_type, player_num):
        """Get heuristic score for a move from the alpha-beta agent."""
        return _lib.evaluateMoveScore(row, col, piece_type, player_num)


class BoopAgent:
    """Python wrapper for the C++ BoopAgent."""

    def __init__(self, player_num):
        """
        Create an agent for the specified player.
        player_num: 1 or 2
        """
        self.agent = _lib.createAgent(player_num)
        self.player_num = player_num

    def __del__(self):
        if hasattr(self, "agent"):
            _lib.destroyAgent(self.agent)

    def get_best_move(self, depth=4):
        """
        Get best move using minimax with alpha-beta pruning.
        Returns: (row, col, piece_type, score)
        """
        row = ctypes.c_int()
        col = ctypes.c_int()
        piece_type = ctypes.c_int()
        score = ctypes.c_int()

        _lib.getAgentMove(
            self.agent,
            depth,
            ctypes.byref(row),
            ctypes.byref(col),
            ctypes.byref(piece_type),
            ctypes.byref(score),
        )

        return row.value, col.value, piece_type.value, score.value
