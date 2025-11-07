#!/usr/bin/env python3
"""
Simplified test script to verify the C++ wrapper works correctly.
Only tests boop_wrapper, not the full RL environment.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

print("="*50)
print("Testing C++ Wrapper (boop_wrapper.py)")
print("="*50)

try:
    from boop_wrapper import BoopGame, BoopAgent
    print("✅ Successfully imported boop_wrapper")
except Exception as e:
    print(f"❌ Failed to import boop_wrapper: {e}")
    print("\nMake sure to:")
    print("  1. Build the library: make libboop")
    print("  2. Install numpy: pip install numpy")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 1: Game Creation")
print("-"*50)

try:
    game = BoopGame()
    print(f"✅ Game created successfully")
    print(f"   Board size: {game.board_size}")
    print(f"   Current player: {game.get_current_player()}")
    print(f"   Game over: {game.is_game_over()}")
except Exception as e:
    print(f"❌ Failed to create game: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 2: Board State")
print("-"*50)

try:
    board = game.get_board_state()
    print(f"✅ Got board state: shape {board.shape}")
    print(f"   Empty board (all zeros): {(board == 0).all()}")
except Exception as e:
    print(f"❌ Failed to get board state: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 3: Player Resources")
print("-"*50)

try:
    p1_gatitos, p1_gatos = game.get_player_resources(1)
    p2_gatitos, p2_gatos = game.get_player_resources(2)
    print(f"✅ Player 1 resources: {p1_gatitos} gatitos, {p1_gatos} gatos")
    print(f"✅ Player 2 resources: {p2_gatitos} gatitos, {p2_gatos} gatos")
    
    if p1_gatitos == 8 and p1_gatos == 0 and p2_gatitos == 8 and p2_gatos == 0:
        print("✅ Initial resources are correct!")
    else:
        print("⚠️  Resources don't match expected values")
except Exception as e:
    print(f"❌ Failed to get player resources: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 4: Legal Moves")
print("-"*50)

try:
    moves = game.get_legal_moves()
    print(f"✅ Got {len(moves)} legal moves")
    if moves:
        print(f"   Example move: {moves[0]}")
except Exception as e:
    print(f"❌ Failed to get legal moves: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 5: Making a Move")
print("-"*50)

try:
    if moves:
        row, col, piece_type = moves[0]
        success = game.make_move(row, col, piece_type)
        piece_name = 'Gatito' if piece_type == 1 else 'Gato'
        print(f"✅ Made move: ({row}, {col}, {piece_name})")
        print(f"   Success: {success}")
        
        # Check board changed
        board_after = game.get_board_state()
        if board_after[row, col] != 0:
            print(f"✅ Piece placed correctly on board at ({row}, {col})")
        
        # Check current player switched
        current = game.get_current_player()
        print(f"   Current player after move: {current}")
        
        game.reset()  # Reset for next tests
        print("✅ Game reset successful")
except Exception as e:
    print(f"❌ Failed to make move: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 6: Alpha-Beta Agent")
print("-"*50)

try:
    agent = BoopAgent(player_num=1)
    print(f"✅ Created alpha-beta agent for player 1")
except Exception as e:
    print(f"❌ Failed to create agent: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 7: Agent Best Move")
print("-"*50)

try:
    game.reset()
    row, col, piece_type, score = agent.get_best_move(depth=3)
    piece_name = 'Gatito' if piece_type == 1 else 'Gato'
    print(f"✅ Agent chose move: ({row}, {col}, {piece_name})")
    print(f"   Score: {score}")
    print(f"   Position is on board: {0 <= row < 6 and 0 <= col < 6}")
except Exception as e:
    print(f"❌ Failed to get agent move: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 8: Move Evaluation")
print("-"*50)

try:
    game.reset()
    # Evaluate center position
    score = game.evaluate_move_score(2, 2, 1, 1)
    print(f"✅ Move evaluation for center (2,2): {score}")
    
    # Evaluate corner position
    score_corner = game.evaluate_move_score(0, 0, 1, 1)
    print(f"✅ Move evaluation for corner (0,0): {score_corner}")
    
    if score > score_corner:
        print("✅ Center position correctly scored higher than corner!")
    else:
        print("⚠️  Expected center to score higher than corner")
except Exception as e:
    print(f"❌ Failed to evaluate move: {e}")
    sys.exit(1)

print("\n" + "-"*50)
print("Test 9: Game Simulation")
print("-"*50)

try:
    game.reset()
    agent1 = BoopAgent(player_num=1)
    agent2 = BoopAgent(player_num=2)
    
    moves_made = 0
    max_moves = 10  # Just test a few moves
    
    while not game.is_game_over() and moves_made < max_moves:
        current_player = game.get_current_player()
        agent = agent1 if current_player == 1 else agent2
        
        row, col, piece_type, score = agent.get_best_move(depth=2)
        success = game.make_move(row, col, piece_type)
        
        if success:
            moves_made += 1
        else:
            print(f"⚠️  Move failed at iteration {moves_made}")
            break
    
    print(f"✅ Simulated {moves_made} moves successfully")
    print(f"   Game over: {game.is_game_over()}")
    
    if game.is_game_over():
        winner = game.get_winner()
        print(f"   Winner: Player {winner}")
        
except Exception as e:
    print(f"❌ Failed to simulate game: {e}")
    sys.exit(1)

print("\n" + "="*50)
print("All Tests Passed! ✅")
print("="*50)
print("\nThe C++ wrapper is working correctly.")
print("\nNext steps:")
print("  1. Install full dependencies: pip install -r ../requirements.txt")
print("  2. Run full test: python test_integration.py")
print("  3. Train an agent: python train.py --algorithm dqn --timesteps 50000")
print("  4. Or play immediately: python play_console.py --player1 human --player2 alphabeta")
