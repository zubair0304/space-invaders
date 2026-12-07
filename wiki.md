Space Invaders: Development and Testing
Team Responsibilities:
Requirement 1 – Destiny Godwin 
Requirement 2 – Density Godwin
Requirement 3 – Zubair Mohmoud

Requirement 1 – Invaders
Destiny Godwin
Design and Implementation – To be completed
Development progress (branch, issues and commits) – To be completed
Testing Results and Evidence – To be completed	

Requirement 2 – Player and Projectiles
Destiny Godwin
Design and Implementation – To be completed
Development log (branch, issues and commits) – To be completed
Testing results and evidence – to be completed

Requirement 3 – Destructible barriers
Zubair Mohmoud
Branch – features/barriers  
Design and Implementation – 
There are four green barriers that were built from an 8 x 8-pixel rectangular boxes by using a separate barriers.py file. A design that was block based was designed to make sure the barriers could be diminished gradually. The pattern uses 0 for empty space and 1 for solid blocks creating 44 blocks per barrier and 176 in total.
Implement block generates a rectangle, implement_barrier builds one barrier using nested loops, implement_every_barrier spaces four barriers across the whole screen, damage_ barriers use colliderect to detect an impact and removes one block.

Development Progress:
Commits:
4dc3541- Created the barrier configuration such as the color size and pattern
7c1ce43 - Created four green barriers and created a visual demonstration
058c4bc – Implemented barrier destruction, being able to detect collision and automated unit tests.
881675d – Changed the automated unit tests to pytest with all five tests passing
0232275 – Developed and made the barrier collision handing and added comments to the code.
These commits show the development from the start to the end from when the barrier design started all the way to the testing.





Testing:
The barrier functionality was tested on its own using demo_barriers.py wherever the mouse clicks stimulated projectile impacts. This shows that the four green barriers slowly diminished when hit.
Automated testing was carried out using pytest in test_barriers.py
Test
Barrier Generated – Passed
Bullet Collision – Passed
Missed Bullet – Passed
Repeated Damage – Passed
Empty Barrier List – Passed
All five automated tests passed in 18 seconds. There will be more testing done after the integration with the main game.


Integration and Final Testing:
To be completed
