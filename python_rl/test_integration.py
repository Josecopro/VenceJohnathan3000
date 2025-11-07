#!/usr/bin/env python3
"""
Test script to verify the Python-C++ integration works correctly.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from boop_wrapper import BoopGame, BoopAgent
    print("✅ Successfully imported boop_wrapper")
except Exception as e:
    print(f"❌ Failed to import boop_wrapper: {e}")
    sys.exit(1)

try:
    from boop_env import BoopEnv, make_boop_env
    print("✅ Successfully imported boop_env")
except Exception as e:
    print(f"❌ Failed to import boop_env: {e}")
    sys.exit(1)

print("\n" + "="*50)
print("Testing C++ Wrapper")
print("="*50)

# Test game creation
try:
    game = BoopGame()
    print(f"✅ Game created successfully")
    print(f"   Board size: {game.board_size}")
    print(f"   Current player: {game.get_current_player()}")
    print(f"   Game over: {game.is_game_over()}")
except Exception as e:
    print(f"❌ Failed to create game: {e}")
    sys.exit(1)

# Test board state
try:
    board = game.get_board_state()
    print(f"✅ Got board state: {board.shape}")
except Exception as e:
    print(f"❌ Failed to get board state: {e}")
    sys.exit(1)

# Test resources
try:
    p1_gatitos, p1_gatos = game.get_player_resources(1)
    print(f"✅ Player 1 resources: {p1_gatitos} gatitos, {p1_gatos} gatos")
except Exception as e:
    print(f"❌ Failed to get player resources: {e}")
    sys.exit(1)

# Test legal moves
try:
    moves = game.get_legal_moves()
    print(f"✅ Got {len(moves)} legal moves")
except Exception as e:
    print(f"❌ Failed to get legal moves: {e}")
    sys.exit(1)

# Test making a move
try:
    if moves:
        row, col, piece_type = moves[0]
        success = game.make_move(row, col, piece_type)
        print(f"✅ Made move: ({row}, {col}, {'Gatito' if piece_type == 1 else 'Gato'}) - Success: {success}")
        game.reset()  # Reset for next test
except Exception as e:
    print(f"❌ Failed to make move: {e}")
    sys.exit(1)

# Test agent
try:
    agent = BoopAgent(player_num=1)
    print(f"✅ Created alpha-beta agent for player 1")
except Exception as e:
    print(f"❌ Failed to create agent: {e}")
    sys.exit(1)

# Test agent move
try:
    game.reset()
    row, col, piece_type, score = agent.get_best_move(depth=3)
    print(f"✅ Agent move: ({row}, {col}, {'Gatito' if piece_type == 1 else 'Gato'}), Score: {score}")
except Exception as e:
    print(f"❌ Failed to get agent move: {e}")
    sys.exit(1)

# Test move evaluation
try:
    game.reset()
    score = game.evaluate_move_score(2, 2, 1, 1)
    print(f"✅ Move evaluation score: {score}")
except Exception as e:
    print(f"❌ Failed to evaluate move: {e}")
    sys.exit(1)

print("\n" + "="*50)
print("Testing Gymnasium Environment")
print("="*50)

# Test environment creation
try:
    env = make_boop_env(use_opponent=False, use_alpha_beta_reward=True)
    print(f"✅ Created Gymnasium environment")
    print(f"   Observation space: {env.observation_space}")
    print(f"   Action space: {env.action_space}")
except Exception as e:
    print(f"❌ Failed to create environment: {e}")
    sys.exit(1)

# Test environment reset
try:
    obs, info = env.reset()
    print(f"✅ Environment reset successful")
    print(f"   Observation shape: {obs.shape}")
    print(f"   Info: {info}")
except Exception as e:
    print(f"❌ Failed to reset environment: {e}")
    sys.exit(1)

# Test environment step
try:
    # Find a valid action
    valid_action = None
    for action in range(env.action_space.n):
        if env._is_valid_action(action):
            valid_action = action
            break
    
    if valid_action is not None:
        obs, reward, terminated, truncated, info = env.step(valid_action)
        print(f"✅ Environment step successful")
        print(f"   Action: {valid_action}")
        print(f"   Reward: {reward}")
        print(f"   Terminated: {terminated}")
        print(f"   Truncated: {truncated}")
    else:
        print("⚠️  No valid actions found (unusual)")
except Exception as e:
    print(f"❌ Failed to step environment: {e}")
    sys.exit(1)

# Test environment with opponent
try:
    env_with_opponent = make_boop_env(use_opponent=True, use_alpha_beta_reward=True)
    print(f"✅ Created environment with alpha-beta opponent")
except Exception as e:
    print(f"❌ Failed to create environment with opponent: {e}")
    sys.exit(1)

print("\n" + "="*50)
print("All Tests Passed! ✅")
print("="*50)
print("\nThe Python-C++ integration is working correctly.")
print("You can now proceed to train and evaluate agents.")
print("\nNext steps:")
print("  1. Train an agent: python train.py --algorithm dqn --timesteps 50000")
print("  2. Evaluate: python evaluate.py models/dqn_final.zip --n-games 10")
print("  3. Play: python play_console.py --player1 human --player2 alphabeta")
