# TankGameDemo
![Gameplay Demo](assets/gameplay.gif)

A fast-paced, arcade survival shooter built with Panda3D in Python. 
Drive a tank, survive endless waves of enemies, and rack up the highest score you can! The difficulty naturally escalates the longer you survive.

## Features
- **Panda3D Engine**: Fast physics and collision detection using Panda3D's native collision traverser.
- **Progressive Difficulty**: Enemy spawn rates dynamically accelerate as your score increases.

### Controls
- **W, A, S, D**: Drive and steer the tank.
- **Mouse**: Aim the turret.
- **Left Click**: Fire weapon.
- **Enter**: Start game / Restart on Game Over.

## Code Architecture
This project is structured with scalability, separation of concerns, and clean code principles in mind:
- **Orchestrator (`main.py`)**: The main game loop is heavily decoupled. It delegates tasks to specialized subsystems rather than running monolithic logic.
- **Component Systems (`src/systems/`)**: Handles audio and particle effects independently from entity logic.
- **Entity Model (`src/entities/`)**: Player, enemies, and bullets inherit from a common `Entity` base class to standardize lifecycle management (`update()`, `destroy()`).
- **State Machine (`src/core/fsm.py`)**: Uses Panda3D's native FSM to strictly control game flow (Start, Playing, GameOver).
- **Collision Dispatcher (`src/core/collision.py`)**: Centralizes the Panda3D collision event routing, keeping physics logic completely separate from rendering logic.