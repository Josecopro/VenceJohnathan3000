#pragma once

#include "BoopGame.h"
#include "Agent.h"
#include <vector>
#include <tuple>

extern "C"
{
    // Game state management
    void *createGame();
    void destroyGame(void *game);
    void resetGame(void *game);

    // Game state queries
    int getBoardSize();
    int getPiece(int row, int col); // Returns: 0=empty, 1=p1_gatito, 2=p1_gato, -1=p2_gatito, -2=p2_gato
    bool isGameOver();
    int getWinner(); // Returns: 0=none, 1=player1, 2=player2
    int getCurrentPlayer(); // Returns: 1 or 2

    // Player resources
    int getPlayer1Gatitos();
    int getPlayer1Gatos();
    int getPlayer2Gatitos();
    int getPlayer2Gatos();

    // Actions
    bool makeMove(int row, int col, int pieceType); // pieceType: 1=GATITO, 2=GATO
    void getBoardState(int *output); // Returns flattened 6x6 board

    // Agent functionality
    void *createAgent(int playerNum); // playerNum: 1 or 2
    void destroyAgent(void *agent);
    void getAgentMove(void *agent, int depth, int *row, int *col, int *pieceType, int *score);
    int evaluateMoveScore(int row, int col, int pieceType, int playerNum); // Get heuristic score for a move
}
