import math
import random
from dataclasses import dataclass
from panda3d.core import CardMaker, TransparencyAttrib, Point3
from src.core.config import ParticleConfig, AssetPaths
@dataclass
class Particle:
    """Tracks a single particle's scene node and remaining lifetime."""
    node: object  # NodePath
    time_left: float
    max_life: float
    target_scale: float = 1.0
class ParticleManager:
    def __init__(self, render, loader, config: ParticleConfig, assets: AssetPaths):
        self._render = render
        self._config = config
        self.dust_texture = loader.loadTexture(assets.dust_texture)
        self.explosion_texture = loader.loadTexture(assets.explosion_texture) if hasattr(assets, 'explosion_texture') else self.dust_texture
        self.active_dust: list[Particle] = []
        self.dust_timer = 0.0
        self.active_flashes: list[Particle] = []
    def spawn_single_puff(self, world_position):
        """Generate a single cartoon puff at a world coordinate."""
        cfg = self._config
        cm = CardMaker("dust_puff")
        cm.setFrame(-0.5, 0.5, -0.5, 0.5)
        puff = self._render.attachNewNode(cm.generate())
        puff.setTexture(self.dust_texture)
        puff.setTransparency(TransparencyAttrib.MAlpha)
        puff.setBillboardPointEye()
        puff.setColor(*cfg.dust_color)
        puff.setPos(world_position)
        puff.setR(random.uniform(0, 360))
        lifespan = random.uniform(cfg.dust_lifespan_min, cfg.dust_lifespan_max)
        self.active_dust.append(Particle(puff, lifespan, lifespan, cfg.dust_max_scale))
    def spawn_flash(self, world_position):
        """Spawn an instantaneous muzzle flash at the barrel tip."""
        cfg = self._config
        cm = CardMaker("muzzle_flash")
        cm.setFrame(-0.5, 0.5, -0.5, 0.5)
        flash = self._render.attachNewNode(cm.generate())
        flash.setTexture(self.dust_texture)
        flash.setTransparency(TransparencyAttrib.MAlpha)
        flash.setBillboardPointEye()
        flash.setColor(*cfg.flash_color)
        flash.setPos(world_position)
        flash.setR(random.uniform(0, 360))
        self.active_flashes.append(
            Particle(flash, cfg.flash_lifespan, cfg.flash_lifespan, cfg.flash_scale)
        )

    def spawn_explosion(self, world_position):
        """Spawn an explosion effect for destroyed enemies."""
        cfg = self._config
        cm = CardMaker("explosion_flash")
        cm.setFrame(-0.5, 0.5, -0.5, 0.5)
        flash = self._render.attachNewNode(cm.generate())
        flash.setTexture(self.explosion_texture)
        flash.setTransparency(TransparencyAttrib.MAlpha)
        flash.setBillboardPointEye()
        flash.setColor(0.3 , 0.3, 0.3, 1.0)
        flash.setPos(world_position)
        flash.setR(random.uniform(0, 360))
        self.active_flashes.append(
            Particle(flash, cfg.flash_lifespan * 3, cfg.flash_lifespan * 3, cfg.flash_scale * 4)
        )
        for _ in range(8):
            pos = world_position + Point3(
                random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 2)
            )
            self.spawn_single_puff(pos)
    def update(self, dt, velocity, player_node):
        """Spawn wheel dust and animate all active particles."""
        cfg = self._config
        # Wheel tracking — spawn puffs when moving
        if abs(velocity) > cfg.dust_velocity_threshold:
            self.dust_timer += dt
            if self.dust_timer > cfg.dust_spawn_interval:
                self.dust_timer = 0.0
                left_offset = Point3(*cfg.left_wheel_offset)
                right_offset = Point3(*cfg.right_wheel_offset)
                left_world = self._render.getRelativePoint(player_node, left_offset)
                right_world = self._render.getRelativePoint(player_node, right_offset)
                self.spawn_single_puff(left_world)
                self.spawn_single_puff(right_world)
        # Animate dust puffs
        surviving_dust = []
        for p in self.active_dust:
            p.time_left -= dt
            if p.time_left <= 0:
                p.node.removeNode()
            else:
                progress = 1.0 - (p.time_left / p.max_life)
                curve = math.sin(progress * math.pi)
                p.node.setScale(p.target_scale * curve)
                # Fade near end of life
                if progress > 0.5:
                    p.node.setAlphaScale((1.0 - progress) / 0.3)
                # Drift upward
                p.node.setZ(p.node.getZ() + dt * cfg.dust_rise_speed)
                surviving_dust.append(p)
        self.active_dust = surviving_dust
        # Animate muzzle flashes
        surviving_flashes = []
        for p in self.active_flashes:
            p.time_left -= dt
            if p.time_left <= 0:
                p.node.removeNode()
            else:
                progress = 1.0 - (p.time_left / p.max_life)
                curve = math.sin(progress * math.pi)
                p.node.setScale(p.target_scale * curve)
                surviving_flashes.append(p)
        self.active_flashes = surviving_flashes