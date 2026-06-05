from panda3d.core import TextNode
from direct.gui.OnscreenText import OnscreenText
class HUD:
    def __init__(self, font=None):
        self.score_text = OnscreenText(
            text="Score: 0",
            pos=(-1.3, 0.9),
            scale=0.07,
            fg=(1, 1, 1, 1),
            align=TextNode.ALeft,
            mayChange=True,
            font=font,
        )
        self.center_text = OnscreenText(
            text="",
            pos=(0, 0.2),
            scale=0.1,
            fg=(1, 1, 1, 1),
            align=TextNode.ACenter,
            mayChange=True,
            font=font,
        )
        self.warning_text = OnscreenText(
            text="",
            pos=(0, 0.5),
            scale=0.07,
            fg=(1, 1, 1, 1),
            align=TextNode.ACenter,
            mayChange=True,
            font=font,
        )
        self._message_timer = 0.0
    # Public API
    def set_score(self, score: int):
        """Update the score display."""
        self.score_text.setText(f"Score: {score}")
    def show_start_screen(self):
        """Display the initial start prompt."""
        self.center_text.setText("PRESS ENTER TO START")
    def show_game_over(self, score: int):
        """Display the game-over screen with final score."""
        self.center_text.setText(
            f"GAME OVER!\nScore: {score}\nPress ENTER to Restart"
        )
    def show_message(self, text: str, duration: float = 2.0):
        """Display a temporary message in the center of the screen."""
        self.warning_text.setText(text)
        self._message_timer = duration
    def clear_message(self):
        """Clear the center message immediately."""
        self.center_text.setText("")
        self.warning_text.setText("")
        self._message_timer = 0.0
    def update(self, dt: float, game_is_playing: bool):
        """Tick down the temporary message timer."""
        if self._message_timer > 0:
            self._message_timer -= dt
            if self._message_timer <= 0 and game_is_playing:
                self.warning_text.setText("")