from panda3d.core import CollisionNode, CollisionSphere, BitMask32
from src.entities.base import Entity
from src.core.config import BulletConfig, AssetPaths
class Bullet(Entity):
    def __init__(self, render, loader, traverser, collision_handler,
                 start_pos, direction, target_mask,
                 config: BulletConfig, assets: AssetPaths):
        super().__init__()
        self._traverser = traverser
        # Invisible root node for physics/movement
        self.node = render.attachNewNode("bullet_root")
        self.node.setPos(start_pos)
        # Orient the root to face the travel direction
        self.node.lookAt(self.node.getPos() + direction)
        # Visual model as a child of the root
        self.visual = loader.loadModel(assets.bullet_model)
        self.visual.reparentTo(self.node)
        self.visual.setP(-90)  # Tilt to lay flat along +Y
        # Collision setup
        self.coll_solid = CollisionSphere(0, 0, 0, config.collision_radius)
        self.coll_node = CollisionNode("bullet_collider")
        self.coll_node.addSolid(self.coll_solid)
        self.coll_node.setIntoCollideMask(BitMask32.allOff())
        self.coll_node.setFromCollideMask(target_mask)
        self.coll_np = self.node.attachNewNode(self.coll_node)
        self.coll_np.setPythonTag("bullet", self)
        traverser.addCollider(self.coll_np, collision_handler)
        # Movement state
        self.direction = direction
        self.speed = config.speed
        self.age = 0.0
        self.max_age = config.max_age
    def update(self, dt: float) -> None:
        """Move forward and expire after max_age."""
        self.age += dt
        if self.age > self.max_age:
            self.destroy()
            return
        self.node.setPos(self.node.getPos() + self.direction * self.speed * dt)
    def destroy(self) -> None:
        """Remove collider and clean up."""
        self._cleanup_collider(self._traverser, self.coll_np)
        super().destroy()