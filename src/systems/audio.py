from src.core.config import AudioConfig, AssetPaths
class AudioManager:
    def __init__(self, loader, config: AudioConfig, assets: AssetPaths):
        self._config = config
        # Engine sound (looped)
        self.engine_sound = loader.loadSfx(assets.engine_sound)
        self.engine_sound.setLoop(True)
        self.engine_sound.setVolume(config.engine_idle_volume)
        self.engine_sound.play()
        # Shoot sound (one-shot)
        self.shoot_sfx = loader.loadSfx(assets.shoot_sound)
        self.shoot_sfx.setVolume(config.shoot_volume)
    def update_engine(self, velocity, max_speed):
        """Scale engine pitch and volume based on current velocity."""
        cfg = self._config
        speed_ratio = abs(velocity) / max_speed
        self.engine_sound.setPlayRate(
            cfg.engine_idle_pitch + (speed_ratio * cfg.engine_pitch_range)
        )
        self.engine_sound.setVolume(
            cfg.engine_idle_volume + (speed_ratio * cfg.engine_max_extra_volume)
        )
    def play_shoot_sfx(self):
        """Trigger the shooting sound effect."""
        if self.shoot_sfx:
            self.shoot_sfx.play()
    def stop_engine(self):
        self.engine_sound.stop()
    def start_engine(self):
        self.engine_sound.play()