from direct.fsm.FSM import FSM
class GameFSM(FSM):
    """
    Manages game state transitions.
    The FSM receives a reference to the game (TankGameDemo) so it can
    toggle player visibility, update HUD, etc. during transitions.
    """
    def __init__(self, game):
        super().__init__("GameFSM")
        self.game = game
    # Start state
    def enterStart(self):
        """Initial state — player hidden, start prompt shown."""
        self.game.player.node.hide()
        self.game.hud.show_start_screen()
    def exitStart(self):
        pass
    # Playing state
    def enterPlaying(self):
        """Reset everything and begin a new game."""
        game = self.game
        # Reset player
        game.player.reset()
        game.player.audio.start_engine()
        # Clear existing entities
        for enemy in game.enemies:
            enemy.destroy()
        game.enemies.clear()
        for bullet in game.bullets:
            bullet.destroy()
        game.bullets.clear()
        # Reset systems
        game.score = 0
        game.hud.set_score(0)
        game.hud.clear_message()
        game.spawner.reset()
        game.collision_dispatcher.clear()
    def exitPlaying(self):
        pass
    # GameOver state
    def enterGameOver(self):
        """Player is dead — show game-over screen."""
        self.game.hud.show_game_over(self.game.score)
        self.game.player.node.hide()
        self.game.player.audio.stop_engine()
    def exitGameOver(self):
        pass
    # Convenience
    @property
    def is_playing(self) -> bool:
        return self.state == "Playing"