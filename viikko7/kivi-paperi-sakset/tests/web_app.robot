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

Game Needs A Two Point Lead After Reaching Three Wins
    Start Game    pvp
    Play Round    k    s
    Play Round    k    p
    Play Round    k    s
    Play Round    k    p
    Play Round    k    s
    Score Should Be    3    2    0
    Game Should Not Be Finished
    Play Round    k    s
    Score Should Be    4    2    0
    Game Should Be Finished
    Page Should Contain    Sinä voitit pelin!
    Play Round    s    k
    Score Should Be    4    2    0

Opponent Also Needs A Two Point Lead After Three Wins
    Start Game    pvp
    Play Round    k    p
    Play Round    k    s
    Play Round    k    p
    Play Round    k    s
    Play Round    k    p
    Score Should Be    2    3    0
    Game Should Not Be Finished
    Play Round    k    p
    Score Should Be    2    4    0
    Game Should Be Finished
    Page Should Contain    Vastustaja voitti pelin.

AI Game Stops At Three Wins With A Two Point Lead
    Start Game    ai
    Play Round    k
    Play Round    p
    Play Round    s
    Score Should Be    0    3    0
    Game Should Be Finished
    Page Should Contain    Vastustaja voitti pelin.

Switching Sides Swaps Scores And Future Round Assignment
    Start Game    pvp
    Play Round    k    s
    Score Should Be    1    0    0
    Switch Sides
    Score Should Be    0    1    0
    Page Should Contain    <span class="score-label">Sinä</span><strong>0</strong>
    Play Round    k    s
    Score Should Be    1    1    0
