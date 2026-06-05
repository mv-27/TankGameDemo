"""
TankGameDemo — main application entry point.
"""

from panda3d.core import (
    loadPrcFileData, AmbientLight, DirectionalLight, ClockObject,
    Vec3, Point3, BitMask32, TextProperties, TextPropertiesManager
)
from direct.showbase.ShowBase import ShowBase

from src.core.config import GameConfig
from src.core.collision import CollisionDispatcher
from src.core.fsm import GameFSM
from src.entities.player import Player
from src.entities.bullet import Bullet
from src.systems.audio import AudioManager
from src.systems.particles import ParticleManager
from src.systems.spawner import EnemySpawner
from src.ui.hud import HUD

loadPrcFileData("", "gltf-skip-axis-conversion False")
loadPrcFileData("", "interpolate-frames #t")


class TankGameDemo(ShowBase):
    def __init__(self):
        super().__init__()

        # Configuration
        self.game_config = GameConfig()
        cfg = self.game_config

        self.win.setClearColor(cfg.display.clear_color)
        self.setBackgroundColor(*cfg.display.background_color)
        self.disableMouse()
        self._setup_lights()

        # Load font if available
        self.ui_font = self.loader.loadFont(cfg.assets.ui_font) if hasattr(self, 'loader') else None

        emoji_font = self.loader.loadFont("assets/emoji.ttf") if hasattr(self, 'loader') else None
        if emoji_font:
            tp = TextProperties()
            tp.setFont(emoji_font)
            TextPropertiesManager.getGlobalPtr().setProperties("emoji", tp)

        # Collision System
        self.collision_dispatcher = CollisionDispatcher()
        self._register_collision_handlers()

        # UI
        self.hud = HUD(self.ui_font)

        # Systems
        audio = AudioManager(self.loader, cfg.audio, cfg.assets)
        particles = ParticleManager(self.render, self.loader, cfg.particle, cfg.assets)

        # Entities
        self.player = Player(
            render=self.render,
            loader=self.loader,
            config=cfg.player,
            assets=cfg.assets,
            audio=audio,
            particles=particles,
        )
        self.player.set_camera_refs(self.camera, self.camLens, self.mouseWatcherNode)

        self.bullets: list[Bullet] = []
        self.enemies = []

        # --- Spawner ---
        self.spawner = EnemySpawner(
            render=self.render,
            loader=self.loader,
            traverser=self.collision_dispatcher.traverser,
            collision_handler=self.collision_dispatcher.handler,
            config=cfg.spawn,
            enemy_config=cfg.enemy,
            assets=cfg.assets,
        )

        # --- Game State ---
        # State Machine
        self.score = 0
        self.fsm = GameFSM(self)

        # --- Input ---
        for key in ["w", "a", "s", "d"]:
            self.accept(key, self.player.update_key, [key, True])
            self.accept(key + "-up", self.player.update_key, [key, False])
        self.accept("mouse1", self._shoot)
        self.accept("enter", self._handle_enter)

        # --- Tasks ---
        self.taskMgr.add(self._update_game, "UpdateGameTask")
        self.taskMgr.add(self._update_camera, "UpdateCameraTask")

        # Start in the Start state
        self.fsm.request("Start")

    # ------------------------------------------------------------------
    # Collision callbacks
    # ------------------------------------------------------------------

    def _register_collision_handlers(self):
        """Wire up the collision dispatch table."""
        d = self.collision_dispatcher
        d.register("bullet", "enemy", self._on_bullet_hit_enemy)
        d.register("bullet", "player", self._on_bullet_hit_player)
        d.register("enemy", "player", self._on_enemy_hit_player)

    def _on_bullet_hit_enemy(self, bullet, enemy):
        if bullet.alive:
            bullet.destroy()
        if enemy.alive:
            pos = enemy.node.getPos()
            enemy.take_damage(1)
            if enemy.hp <= 0:
                self.player.particles.spawn_explosion(pos)
                self.score += 1
                self.hud.set_score(self.score)

    def _on_bullet_hit_player(self, bullet, player):
        if bullet.alive:
            bullet.destroy()
        self._handle_player_hit()

    def _on_enemy_hit_player(self, enemy, player):
        if enemy.alive:
            enemy.destroy()
        self._handle_player_hit()

    def _handle_player_hit(self):
        """Decrement lives and transition to GameOver if needed."""
        self.player.lives -= 1
        if self.player.lives <= 0:
            self.fsm.request("GameOver")
        else:
            self.hud.show_message(
                f"\x01emoji\x01💥\x02 Ouch! Lives remaining: {self.player.lives}", 1.0
            )

    # ------------------------------------------------------------------
    # Input handlers
    # ------------------------------------------------------------------

    def _handle_enter(self):
        """Handle Enter key — start or restart the game."""
        if not self.fsm.is_playing:
            self.fsm.request("Playing")

    def _shoot(self):
        """Fire a bullet from the player's barrel."""
        if not self.fsm.is_playing:
            return

        cfg = self.game_config.bullet
        firing_node = self.player.barrel
        spawn_pos = self.render.getRelativePoint(
            firing_node, Point3(cfg.barrel_length, 0, 0)
        )
        forward_vec = self.render.getRelativeVector(firing_node, Vec3(1, 0, 0))
        forward_vec.setZ(0)
        forward_vec.normalize()

        new_bullet = Bullet(
            render=self.render,
            loader=self.loader,
            traverser=self.collision_dispatcher.traverser,
            collision_handler=self.collision_dispatcher.handler,
            start_pos=spawn_pos,
            direction=forward_vec,
            target_mask=BitMask32.bit(1),
            config=cfg,
            assets=self.game_config.assets,
        )
        self.bullets.append(new_bullet)
        self.player.particles.spawn_flash(spawn_pos)
        self.player.audio.play_shoot_sfx()

    # ------------------------------------------------------------------
    # Game loop
    # ------------------------------------------------------------------

    def _update_camera(self, task):
        """Follow the player with a fixed-offset camera."""
        cam_cfg = self.game_config.camera
        px, py, pz = self.player.node.getPos()
        self.camera.setPos(px, py + cam_cfg.y_offset, pz + cam_cfg.z_offset)
        self.camera.lookAt(self.player.node)
        return task.cont

    def _update_game(self, task):
        """Main game loop — update entities, spawn, resolve collisions, reap dead."""
        dt = ClockObject.getGlobalClock().getDt()

        # HUD timer (works in all states)
        self.hud.update(dt, self.fsm.is_playing)

        if not self.fsm.is_playing:
            return task.cont

        # Update entities
        self.player.update(dt)

        for bullet in self.bullets:
            bullet.update(dt)

        for enemy in self.enemies:
            enemy.update(dt, self.player.node.getPos())

        # Spawn enemies
        new_enemy = self.spawner.update(dt, self.player.node.getPos(), self.score)
        if new_enemy:
            self.enemies.append(new_enemy)

        # Resolve collisions
        self.collision_dispatcher.process(self.render)

        # Reap dead entities
        self.bullets = [b for b in self.bullets if b.alive]
        self.enemies = [e for e in self.enemies if e.alive]

        return task.cont

    # ------------------------------------------------------------------
    # Lighting
    # ------------------------------------------------------------------

    def _setup_lights(self):
        """Set up scene lighting."""
        alight = AmbientLight("alight")
        alight.setColor((0.25, 0.25, 0.3, 1))
        self.render.setLight(self.render.attachNewNode(alight))

        dlight = DirectionalLight("dlight")
        dlight.setColor((0.8, 0.8, 0.8, 1))
        dlnp = self.render.attachNewNode(dlight)
        dlnp.setHpr(-45, -55, 0)
        self.render.setLight(dlnp)


if __name__ == "__main__":
    app = TankGameDemo()
    app.run()