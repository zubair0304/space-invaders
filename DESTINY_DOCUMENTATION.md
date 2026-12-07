# Destiny's Documentation (Requirements 1 & 2)

Developer: Destiny Godwin

User Interface & Audio:
I built the Main Menu and Settings menu using Pygame's event loop and conditional statements. I also integrated the background audio, ensuring that it loops infinitely using pygame.mixer.music.play(-1) so it plays across the menus and gameplay.

Player HUD & Lives:
Instead of standard text, I created a dynamic battery-style life bar using a function that draws rectangles. It uses a loop to check how many lives the player has left and draws empty slots for lost lives.

Testing:
I tested the menu navigation and audio by running the game and checking the terminal output to ensure the theme_song.mp3 file loaded successfully without throwing errors.
