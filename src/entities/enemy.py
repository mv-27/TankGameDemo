import logging
import math
import random
from panda3d.core import CollisionNode, CollisionCapsule, BitMask32, Point3
from direct.actor.Actor import Actor
from src.entities.base import Entity
from src.core.config import EnemyConfig, AssetPaths
log = logging.getLogger(__name__)
class Enemy(Entity):
    def __init__(self, render, loader, traverser, collision_handler,
                 player_pos, config: EnemyConfig, assets: AssetPaths):
        super().__init__()
        self._traverser = traverser
        self._config = config
        self.node = render.attachNewNode("enemy_root")
        # Heading: Handles Direction (Pointing at player)
        self.heading_np = self.node.attachNewNode("heading_node")
        self.model = Actor(assets.enemy_model)
        self.model.reparentTo(self.heading_np)
        # Animation System
        self.model.setBlend(frameBlend=True)
        self.anim_names = self.model.getAnimNames()
        self.active_anim = None
        if self.anim_names:
            self.active_anim = self.anim_names[0]
            log.debug("Loaded armature animation: '%s'", self.active_anim)
            self.model.loop(self.active_anim)
        else:
            log.debug("No animations found in %s.", assets.enemy_model)
        # Spawn at random position around player
        angle = random.uniform(0, math.tau)
        distance = random.uniform(config.spawn_distance_min, config.spawn_distance_max)
        spawn_x = player_pos.getX() + distance * math.cos(angle)
        spawn_y = player_pos.getY() + distance * math.sin(angle)
        self.node.setPos(spawn_x, spawn_y, 0)
        # Collision setup (attached to heading so it doesn't spin)
        self.coll_solid = CollisionCapsule(0, 0, 0.0, 0, 0, 1.0, 0.8)
        self.coll_node = CollisionNode("enemy_collider")
        self.coll_node.addSolid(self.coll_solid)
        self.coll_node.setIntoCollideMask(BitMask32.bit(1))
        self.coll_node.setFromCollideMask(BitMask32.bit(0))
        self.coll_np = self.heading_np.attachNewNode(self.coll_node)
        self.coll_np.setPythonTag("enemy", self)
        # Register with traverser
        traverser.addCollider(self.coll_np, collision_handler)
        # Stats
        self.hp = config.hp
        self.speed = config.base_speed
        self.flash_timer = 0.0
    def take_damage(self, amount: int = 1) -> None:
        """Apply damage and trigger the hit-flash effect."""
        self.hp -= amount
        self.flash_timer = self._config.flash_duration
        # Turn off textures and force bright white
        self.model.setTextureOff(1)
        brightness = self._config.flash_brightness
        self.model.setColor(brightness, brightness, brightness, 1, 1)
        if self.hp <= 0:
            self.destroy()
    def update(self, dt: float, player_pos: Point3 = None) -> None:
        """Move toward the player and update animation speed."""
        if not self.alive:
            return
        cfg = self._config
        # Handle flash duration
        if self.flash_timer > 0:
            self.flash_timer -= dt
            if self.flash_timer <= 0:
                self.model.clearColor()
                self.model.clearTexture()
        # Accelerate
        if self.speed < cfg.max_speed:
            self.speed += cfg.acceleration * dt
        to_player = player_pos - self.node.getPos()
        to_player.setZ(0)
        if to_player.length() > 0:
            to_player.normalize()
            # Move root
            self.node.setPos(self.node.getPos() + to_player * self.speed * dt)
            # Point towards player
            angle_rad = math.atan2(to_player.getY(), to_player.getX())
            angle_deg = angle_rad * (180 / math.pi)
            self.heading_np.setH(angle_deg + cfg.facing_offset)
            self.heading_np.setP(0)
            self.heading_np.setR(0)
            # Dynamic animation speed
            rotations_per_second = self.speed / (2 * math.pi * 1.0)
            if self.active_anim:
                self.model.setPlayRate(rotations_per_second, self.active_anim)
    def destroy(self) -> None:
        """Clean up collider, actor, and scene nodes."""
        self._cleanup_collider(self._traverser, self.coll_np)
        if self.model:
            self.model.cleanup()
            self.model = None
        # node is self.node (the root), base class handles removeNode
        super().destroy()