import logging
from panda3d.core import Vec3, Point3, CollisionNode, CollisionCapsule, BitMask32
from src.entities.base import Entity
from src.core.config import PlayerConfig, AssetPaths
from src.systems.audio import AudioManager
from src.systems.particles import ParticleManager
log = logging.getLogger(__name__)
class Player(Entity):
    def __init__(self, render, loader, config: PlayerConfig, assets: AssetPaths,
                 audio: AudioManager, particles: ParticleManager):
        super().__init__()
        self._render = render
        self._config = config
        # Model Setup
        self.node = loader.loadModel(assets.player_model)
        self.node.reparentTo(render)
        # Consolidate node lookups
        self.turret = self.node.find("**/Turret")
        if self.turret.isEmpty():
            log.warning("No Turret node found in player model — using root as fallback.")
            self.turret = self.node
        # Case-insensitive barrel lookup
        self.barrel = self.node.find("**/tube")
        if self.barrel.isEmpty():
            self.barrel = self.node.find("**/Tube")
        if self.barrel.isEmpty():
            log.warning("No tube node found in player model — defaulting to turret.")
            self.barrel = self.turret
        self.visual_model = self.node.find("**/Hull")
        if self.visual_model.isEmpty():
            self.visual_model = self.node
        # External Systems
        self.audio = audio
        self.particles = particles
        # Collision Setup
        self.coll_node = CollisionNode("player_collider")
        self.coll_node.addSolid(CollisionCapsule(0, 0, 0.5, 0, 0, 0.5, 1))
        self.coll_node.setIntoCollideMask(BitMask32(1))
        self.coll_np = self.node.attachNewNode(self.coll_node)
        self.coll_np.setPythonTag("player", self)
        # Physics State
        self.velocity = 0.0
        self.turn_velocity = 0.0
        self.lives = config.lives
        self.keys = {"w": False, "a": False, "s": False, "d": False}
    # Camera / mouse references set by game after construction
    _camera = None
    _camera_lens = None
    _mouse_watcher = None
    def set_camera_refs(self, camera, camera_lens, mouse_watcher):
        """Provide camera references needed for turret aiming."""
        self._camera = camera
        self._camera_lens = camera_lens
        self._mouse_watcher = mouse_watcher
    def update_key(self, key, state):
        self.keys[key] = state
    def _apply_friction(self, current_val, friction, dt):
        """Helper to reduce code duplication in movement logic."""
        if current_val > 0:
            return max(0.0, current_val - friction * dt)
        if current_val < 0:
            return min(0.0, current_val + friction * dt)
        return 0.0
    def update(self, dt: float) -> float:
        cfg = self._config
        # Steering
        if self.keys["a"]:
            self.turn_velocity += cfg.turn_accel * dt
        elif self.keys["d"]:
            self.turn_velocity -= cfg.turn_accel * dt
        else:
            self.turn_velocity = self._apply_friction(
                self.turn_velocity, cfg.turn_friction, dt
            )
        self.turn_velocity = max(-cfg.max_turn_speed,
                                 min(cfg.max_turn_speed, self.turn_velocity))
        self.node.setH(self.node.getH() + self.turn_velocity * dt)
        # Driving
        if self.keys["w"]:
            self.velocity += cfg.acceleration * dt
        elif self.keys["s"]:
            self.velocity -= cfg.acceleration * dt
        else:
            self.velocity = self._apply_friction(
                self.velocity, cfg.friction, dt
            )
        self.velocity = max(-cfg.max_speed * cfg.reverse_speed_factor,
                            min(cfg.max_speed, self.velocity))
        if self.velocity != 0:
            forward = self._render.getRelativeVector(self.node, Vec3(0, 1, 0))
            forward.setZ(0)
            forward.normalize()
            self.node.setPos(self.node.getPos() + forward * self.velocity * dt)
        # Suspension Tilt
        target_pitch = (self.turn_velocity / cfg.max_turn_speed) * -cfg.max_roll
        target_roll = (self.velocity / cfg.max_speed) * cfg.max_pitch
        stiffness = cfg.suspension_stiffness * dt
        self.visual_model.setP(
            self.visual_model.getP() + (target_pitch - self.visual_model.getP()) * stiffness
        )
        self.visual_model.setR(
            self.visual_model.getR() + (target_roll - self.visual_model.getR()) * stiffness
        )
        # Systems
        self.audio.update_engine(self.velocity, cfg.max_speed)
        self.particles.update(dt, self.velocity, self.node)
        # Turret Aiming
        if (not self.turret.isEmpty()
                and self._mouse_watcher is not None
                and self._mouse_watcher.hasMouse()):
            m_pos = self._mouse_watcher.getMouse()
            p_near, p_far = Point3(), Point3()
            self._camera_lens.extrude(m_pos, p_near, p_far)
            # Convert to world space
            p_near = self._render.getRelativePoint(self._camera, p_near)
            p_far = self._render.getRelativePoint(self._camera, p_far)
            ray_dir = p_far - p_near
            if ray_dir.getZ() != 0:
                t = -p_near.getZ() / ray_dir.getZ()
                target = p_near + ray_dir * t
                target.setZ(self.turret.getZ(self._render))
                self.turret.lookAt(self._render, target)
                self.turret.setH(self.turret.getH() + 90)
    def reset(self) -> None:
        """Reset player state for a new game."""
        self.lives = self._config.lives
        self.node.setPos(0, 0, 0)
        self.node.setHpr(0, 0, 0)
        self.velocity = 0.0
        self.turn_velocity = 0.0
        self.node.show()
    def destroy(self) -> None:
        self.audio = None
        self.particles = None
        super().destroy()