#include "BoopWrapper.h"
#include <iostream>

extern "C"
{
    void *createGame()
    {
        return Boop::getInstance();
    }

    void destroyGame(void *game)
    {
        // Singleton, no destruimos
        (void)game;
    }

    void resetGame(void *game)
    {
        Boop *boop = static_cast<Boop *>(game);
        boop->reset();
    }

    int getBoardSize()
    {
        return 6;
    }

    int getPiece(int row, int col)
    {
        Boop *game = Boop::getInstance();
        Piece *piece = game->board.getPiece(row, col);

        if (!piece)
            return 0;

        int sign = (piece->player == &game->player1) ? 1 : -1;
        int type = (piece->piece_type == PieceType::GATITO) ? 1 : 2;

        return sign * type;
    }

    bool isGameOver()
    {
        Boop *game = Boop::getInstance();
        return game->gameOver;
    }

    int getWinner()
    {
        Boop *game = Boop::getInstance();
        if (!game->gameOver || !game->winner)
            return 0;
        return (game->winner == &game->player1) ? 1 : 2;
    }

    int getCurrentPlayer()
    {
        Boop *game = Boop::getInstance();
        return (game->currentPlayer == &game->player1) ? 1 : 2;
    }

    int getPlayer1Gatitos()
    {
        Boop *game = Boop::getInstance();
        return game->player1.gatitos_disponibles;
    }

    int getPlayer1Gatos()
    {
        Boop *game = Boop::getInstance();
        return game->player1.gatos_disponibles;
    }

    int getPlayer2Gatitos()
    {
        Boop *game = Boop::getInstance();
        return game->player2.gatitos_disponibles;
    }

    int getPlayer2Gatos()
    {
        Boop *game = Boop::getInstance();
        return game->player2.gatos_disponibles;
    }

    bool makeMove(int row, int col, int pieceType)
    {
        Boop *game = Boop::getInstance();
        PieceType type = (pieceType == 1) ? PieceType::GATITO : PieceType::GATO;
        return game->placePiece(row, col, type);
    }

    void getBoardState(int *output)
    {
        for (int i = 0; i < 6; i++)
        {
            for (int j = 0; j < 6; j++)
            {
                output[i * 6 + j] = getPiece(i, j);
            }
        }
    }

    void *createAgent(int playerNum)
    {
        Boop *game = Boop::getInstance();
        Player *me = (playerNum == 1) ? &game->player1 : &game->player2;
        Player *opponent = (playerNum == 1) ? &game->player2 : &game->player1;
        return new boop::BoopAgent(me, opponent);
    }

    void destroyAgent(void *agent)
    {
        boop::BoopAgent *boopAgent = static_cast<boop::BoopAgent *>(agent);
        delete boopAgent;
    }

    void getAgentMove(void *agent, int depth, int *row, int *col, int *pieceType, int *score)
    {
        boop::BoopAgent *boopAgent = static_cast<boop::BoopAgent *>(agent);
        auto result = boopAgent->findBestMove(depth);
        *row = std::get<0>(result);
        *col = std::get<1>(result);
        *pieceType = (std::get<2>(result) == PieceType::GATITO) ? 1 : 2;
        *score = std::get<3>(result);
    }

    int evaluateMoveScore(int row, int col, int pieceType, int playerNum)
    {
        Boop *game = Boop::getInstance();
        Player *me = (playerNum == 1) ? &game->player1 : &game->player2;
        Player *opponent = (playerNum == 1) ? &game->player2 : &game->player1;

        PieceType type = (pieceType == 1) ? PieceType::GATITO : PieceType::GATO;
        return boop::evaluatePosition(row, col, type, me, opponent);
    }
}
