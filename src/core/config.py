from dataclasses import dataclass, field

# Asset paths
@dataclass(frozen=True)
class AssetPaths:
    """Centralizes every asset reference so nothing is scattered across modules."""
    player_model: str = "assets/player.bam"
    enemy_model: str = "assets/enemy.glb"
    bullet_model: str = "assets/bullet.bam"
    engine_sound: str = "assets/engine.ogg"
    shoot_sound: str = "assets/shoot.wav"
    dust_texture: str = "assets/smoke.png"
    explosion_texture: str = "assets/explosion.png"
    ui_font: str = "assets/JetBrainsMono.ttf"
# Entity configs
@dataclass(frozen=True)
class PlayerConfig:
    max_speed: float = 18.0
    reverse_speed_factor: float = 0.5  # reverse caps at max_speed * this
    acceleration: float = 60.0
    friction: float = 50.0
    max_turn_speed: float = 150.0
    turn_accel: float = 600.0
    turn_friction: float = 400.0
    max_pitch: float = 3.5
    max_roll: float = 4.5
    suspension_stiffness: float = 12.0
    lives: int = 3
@dataclass(frozen=True)
class EnemyConfig:
    hp: int = 3
    base_speed: float = 3.0
    max_speed: float = 32.0
    acceleration: float = 1.5
    spawn_distance_min: float = 25.0
    spawn_distance_max: float = 35.0
    facing_offset: float = -90.0
    flash_duration: float = 0.05
    flash_brightness: float = 0.5
@dataclass(frozen=True)
class BulletConfig:
    speed: float = 60.0
    max_age: float = 1.5
    collision_radius: float = 0.3
    barrel_length: float = 0.4
# System configs
@dataclass(frozen=True)
class CameraConfig:
    y_offset: float = -35.0
    z_offset: float = 45.0
@dataclass(frozen=True)
class SpawnConfig:
    initial_interval: float = 1.5
    min_interval: float = 0.4
    interval_decrement: float = 0.05
@dataclass(frozen=True)
class AudioConfig:
    engine_idle_volume: float = 0.05
    engine_max_extra_volume: float = 0.2
    engine_idle_pitch: float = 0.7
    engine_pitch_range: float = 0.8
    shoot_volume: float = 0.5
@dataclass(frozen=True)
class ParticleConfig:
    # Dust puffs
    dust_spawn_interval: float = 0.03
    dust_velocity_threshold: float = 1.5
    dust_lifespan_min: float = 0.4
    dust_lifespan_max: float = 0.7
    dust_color: tuple = (1.0, 0.89, 0.59, 0.6)
    dust_max_scale: float = 0.8
    dust_rise_speed: float = 0.8
    # Wheel offsets (local space)
    left_wheel_offset: tuple = (-0.6, 0.0, 0.1)
    right_wheel_offset: tuple = (0.6, 0.0, 0.1)
    # Muzzle flash
    flash_lifespan: float = 0.07
    flash_color: tuple = (1.0, 0.85, 0.1, 1.0)
    flash_scale: float = 2.2
# Window / display
@dataclass(frozen=True)
class DisplayConfig:
    clear_color: tuple = (0.1, 0.1, 0.15, 1.0)
    background_color: tuple = (0.85, 0.75, 0.55)
# Master config
@dataclass(frozen=True)
class GameConfig:
    """Top-level config aggregating all sub-configs."""
    player: PlayerConfig = field(default_factory=PlayerConfig)
    enemy: EnemyConfig = field(default_factory=EnemyConfig)
    bullet: BulletConfig = field(default_factory=BulletConfig)
    camera: CameraConfig = field(default_factory=CameraConfig)
    spawn: SpawnConfig = field(default_factory=SpawnConfig)
    audio: AudioConfig = field(default_factory=AudioConfig)
    particle: ParticleConfig = field(default_factory=ParticleConfig)
    display: DisplayConfig = field(default_factory=DisplayConfig)
    assets: AssetPaths = field(default_factory=AssetPaths)