*** Settings ***
Library          WebAppLibrary.py
Test Setup       Open Application

*** Test Cases ***
Player Versus Player Tracks Wins And Ties
    Start Game    pvp
    Play Round    k    s
    Score Should Be    1    0    0
    Page Should Contain    Voitit kierroksen!
    Play Round    p    p
    Score Should Be    1    0    1
    Page Should Contain    Tasapeli

Basic AI Plays And Updates Score
    Start Game    ai
    Play Round    k
    Score Should Be    0    1    0
    Page Should Contain    Vastustaja voitti kierroksen.

Improved AI Plays And Updates Score
    Start Game    improved-ai
    Play Round    k
    Score Should Be    0    0    1
    Page Should Contain    Tasapeli

Invalid Move Ends The Game And Reset Clears It
    Start Game    pvp
    Play Round    invalid    k
    Game Should Be Finished
    Page Should Contain    Virheellinen siirto päätti pelin.
    Reset Game
    Page Should Contain    Valitse vastustaja
