
from src.core.config import SpawnConfig, EnemyConfig, AssetPaths
from src.entities.enemy import Enemy
class EnemySpawner:
    def __init__(self, render, loader, traverser, collision_handler,
                 config: SpawnConfig, enemy_config: EnemyConfig,
                 assets: AssetPaths):
        self._render = render
        self._loader = loader
        self._traverser = traverser
        self._collision_handler = collision_handler
        self._config = config
        self._enemy_config = enemy_config
        self._assets = assets
        self.spawn_timer = 0.0
        self.spawn_interval = config.initial_interval
    def update(self, dt, player_pos, score=0):
        """
        Advance the spawn timer. Returns a new Enemy if one should spawn,
        or None otherwise.
        """
        self.spawn_interval = max(
            self._config.min_interval,
            self._config.initial_interval - (score * self._config.interval_decrement)
        )
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            return Enemy(
                render=self._render,
                loader=self._loader,
                traverser=self._traverser,
                collision_handler=self._collision_handler,
                player_pos=player_pos,
                config=self._enemy_config,
                assets=self._assets,
            )
        return None
    def reset(self):
        """Reset spawn timer for a new game."""
        self.spawn_timer = 0.0
        self.spawn_interval = self._config.initial_interval
