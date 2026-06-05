from abc import ABC, abstractmethod
class Entity(ABC):
    """Abstract base for anything with a scene-graph node and a lifecycle."""
    def __init__(self):
        self.alive: bool = True
        self.node = None  # Subclasses set this to their root NodePath
    @abstractmethod
    def update(self, dt: float) -> None:
        """Called once per frame while the entity is alive."""
        ...
    def destroy(self) -> None:
        """
        Clean up scene-graph nodes and mark as dead.
        Subclasses should call super().destroy() *after* doing their own
        cleanup (e.g. removing colliders from the traverser).
        """
        if self.node:
            self.node.removeNode()
            self.node = None
        self.alive = False
    def _cleanup_collider(self, traverser, coll_np) -> None:
        """Helper to safely remove a collider from the traverser."""
        if traverser and coll_np and not coll_np.isEmpty():
            traverser.removeCollider(coll_np)