#include "BoopGame.h"

int main()
{
    Boop *game = Boop::getInstance();
    game->play();

    return 0;
}
