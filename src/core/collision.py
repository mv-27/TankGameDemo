import logging
from panda3d.core import CollisionTraverser, CollisionHandlerQueue
log = logging.getLogger(__name__)
# Tags we look for on collision node paths
COLLISION_TAGS = ("bullet", "enemy", "player")
class CollisionDispatcher:
    """
    Owns the CollisionTraverser and CollisionHandlerQueue.
    Register callbacks for (from_tag, into_tag) pairs, then call
    process() each frame to traverse and dispatch.
    """
    def __init__(self):
        self.traverser = CollisionTraverser()
        self.handler = CollisionHandlerQueue()
        self._dispatch_table: dict[tuple[str, str], callable] = {}
    def register(self, from_tag: str, into_tag: str, callback):
        """
        Register a handler for a collision pair.
        Args:
            from_tag: The PythonTag key on the 'from' collision node.
            into_tag: The PythonTag key on the 'into' collision node.
            callback: Called with (from_obj, into_obj) when this pair collides.
        """
        self._dispatch_table[(from_tag, into_tag)] = callback
    def process(self, render):
        """Traverse the scene and dispatch all collision events."""
        self.traverser.traverse(render)
        num_entries = self.handler.getNumEntries()
        if num_entries == 0:
            return
        self.handler.sortEntries()
        for i in range(num_entries):
            entry = self.handler.getEntry(i)
            from_np = entry.getFromNodePath()
            into_np = entry.getIntoNodePath()
            # Safety: nodes may have been destroyed earlier this frame
            if from_np.isEmpty() or into_np.isEmpty():
                continue
            # Find which tags are present on each node
            from_tag, from_obj = self._find_tag(from_np)
            into_tag, into_obj = self._find_tag(into_np)
            if from_tag is None or into_tag is None:
                continue
            handler = self._dispatch_table.get((from_tag, into_tag))
            if handler:
                handler(from_obj, into_obj)
            else:
                log.debug(
                    "Unhandled collision pair: (%s, %s)", from_tag, into_tag
                )
        self.handler.clearEntries()
    def clear(self):
        """Clear pending entries (e.g. on game restart)."""
        self.handler.clearEntries()
    @staticmethod
    def _find_tag(node_path):
        """
        Search a node path for the first recognized PythonTag.
        Returns (tag_name, tagged_object) or (None, None).
        """
        for tag in COLLISION_TAGS:
            obj = node_path.getPythonTag(tag)
            if obj is not None:
                return tag, obj
        return None, None