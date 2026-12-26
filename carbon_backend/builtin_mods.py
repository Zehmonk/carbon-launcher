"""25 genuine, compilable ScriptHookVDotNet3 C# mods embedded in Carbon Launcher."""

from __future__ import annotations

from typing import Dict

BUILTIN_CS_MODS: Dict[str, Dict[str, str]] = {
    "flash_speedster": {
        "filename": "Carbon_FlashSpeedster.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonFlashSpeedster : Script
{
    private bool _enabled;
    private bool _slowMo;
    private int _lastSpark;

    public CarbonFlashSpeedster()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.F)
        {
            _enabled = !_enabled;
            if (!_enabled)
            {
                ResetState();
                Notification.Show("~b~[Carbon]~w~ Режим Флэша: ~r~ВЫКЛ");
            }
            else
            {
                Notification.Show("~b~[Carbon]~w~ Режим Флэша: ~g~ВКЛ~w~ (Shift — рывок, Tab — спидстер-слоумо)");
            }
        }
        else if (_enabled && e.KeyCode == Keys.Tab)
        {
            _slowMo = !_slowMo;
            Function.Call(Hash.SET_TIME_SCALE, _slowMo ? 0.35f : 1.0f);
            GTA.UI.Screen.ShowSubtitle(_slowMo ? "~b~Спидфорс: замедление времени" : "~w~Спидфорс: нормальное время", 1200);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        Player player = Game.Player;

        Function.Call(Hash.SET_RUN_SPRINT_MULTIPLIER_FOR_PLAYER, player.Handle, 1.49f);
        Function.Call(Hash.SET_SWIM_MULTIPLIER_FOR_PLAYER, player.Handle, 1.49f);
        Function.Call(Hash.RESTORE_PLAYER_STAMINA, player.Handle, 1.0f);
        Function.Call(Hash.SET_SUPER_JUMP_THIS_FRAME, player.Handle);
        ped.IsInvincible = true;

        if (!ped.IsInVehicle() && Game.IsKeyPressed(Keys.ShiftKey))
        {
            Vector3 dir = ped.ForwardVector;
            if (ped.IsSprinting || ped.IsRunning)
            {
                ped.ApplyForce(dir * 2.2f);
                if (ped.Speed > 8f)
                {
                    Function.Call(Hash.SET_ENTITY_MAX_SPEED, ped.Handle, 48.0f);
                }
                if (Game.GameTime - _lastSpark > 120)
                {
                    _lastSpark = Game.GameTime;
                    Function.Call(Hash.REQUEST_NAMED_PTFX_ASSET, "core");
                    Function.Call(Hash.USE_PARTICLE_FX_ASSET, "core");
                    Function.Call(Hash.START_PARTICLE_FX_NON_LOOPED_AT_COORD, "ent_sht_electrical_box",
                        ped.Position.X, ped.Position.Y, ped.Position.Z - 0.5f, 0f, 0f, 0f, 0.9f, false, false, false);
                }
            }
        }

        if (ped.IsInMeleeCombat)
        {
            Function.Call(Hash.SET_EXPLOSIVE_MELEE_THIS_FRAME, player.Handle);
        }
    }

    private void ResetState()
    {
        _slowMo = false;
        Function.Call(Hash.SET_TIME_SCALE, 1.0f);
        Function.Call(Hash.SET_RUN_SPRINT_MULTIPLIER_FOR_PLAYER, Game.Player.Handle, 1.0f);
        Function.Call(Hash.SET_SWIM_MULTIPLIER_FOR_PLAYER, Game.Player.Handle, 1.0f);
        if (Game.Player.Character != null && Game.Player.Character.Exists())
        {
            Game.Player.Character.IsInvincible = false;
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        ResetState();
    }
}
""",
    },
    "hulk_smash": {
        "filename": "Carbon_HulkSmash.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonHulkSmash : Script
{
    private bool _enabled;
    private bool _wasAirborne;
    private float _peakZ;

    public CarbonHulkSmash()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.H)
        {
            _enabled = !_enabled;
            if (!_enabled)
            {
                if (Game.Player.Character != null && Game.Player.Character.Exists())
                    Game.Player.Character.IsInvincible = false;
                Notification.Show("~b~[Carbon]~w~ Режим Халка: ~r~ВЫКЛ");
            }
            else
            {
                Notification.Show("~b~[Carbon]~w~ Режим Халка: ~g~ВКЛ~w~ (Супер-прыжок + удар о землю!)");
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (ped.IsInVehicle()) return;

        ped.IsInvincible = true;
        Function.Call(Hash.SET_SUPER_JUMP_THIS_FRAME, Game.Player.Handle);
        Function.Call(Hash.SET_EXPLOSIVE_MELEE_THIS_FRAME, Game.Player.Handle);
        Function.Call(Hash.RESTORE_PLAYER_STAMINA, Game.Player.Handle, 1.0f);

        bool airborne = ped.IsInAir;
        if (airborne)
        {
            if (!_wasAirborne)
            {
                _peakZ = ped.Position.Z;
            }
            else if (ped.Position.Z > _peakZ)
            {
                _peakZ = ped.Position.Z;
            }
        }
        else if (_wasAirborne)
        {
            float drop = _peakZ - ped.Position.Z;
            if (drop > 4.5f)
            {
                Vector3 pos = ped.Position;
                Function.Call(Hash.ADD_EXPLOSION, pos.X, pos.Y, pos.Z - 0.8f, 2, 1.6f, true, false, 1.2f);
                foreach (Vehicle v in World.GetNearbyVehicles(pos, 18f))
                {
                    if (v != null && v.Exists())
                    {
                        Vector3 push = (v.Position - pos);
                        push.Normalize();
                        v.ApplyForce((push + new Vector3(0f, 0f, 0.8f)) * 45f);
                    }
                }
                foreach (Ped p in World.GetNearbyPeds(pos, 14f))
                {
                    if (p != null && p.Exists() && p != ped)
                    {
                        p.Ragdoll(2000);
                        Vector3 push = (p.Position - pos);
                        push.Normalize();
                        p.ApplyForce((push + new Vector3(0f, 0f, 1.1f)) * 28f);
                    }
                }
            }
        }
        _wasAirborne = airborne;
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (Game.Player.Character != null && Game.Player.Character.Exists())
            Game.Player.Character.IsInvincible = false;
    }
}
""",
    },
    "gravity_gun": {
        "filename": "Carbon_GravityGun.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonGravityGun : Script
{
    private bool _enabled;
    private Entity _grabbed;
    private float _holdDistance = 8f;

    public CarbonGravityGun()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.G)
        {
            _enabled = !_enabled;
            if (!_enabled) _grabbed = null;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Гравипушка: ~g~ВКЛ~w~ (E — захват, Q — запуск!)"
                : "~b~[Carbon]~w~ Гравипушка: ~r~ВЫКЛ");
        }
        else if (_enabled && e.KeyCode == Keys.E)
        {
            if (_grabbed != null && _grabbed.Exists())
            {
                _grabbed = null;
                GTA.UI.Screen.ShowSubtitle("~w~Объект отпущен", 700);
            }
            else
            {
                TryGrab();
            }
        }
        else if (_enabled && e.KeyCode == Keys.Q && _grabbed != null && _grabbed.Exists())
        {
            Vector3 launch = GameplayCamera.Direction * 95f;
            _grabbed.Velocity = launch;
            GTA.UI.Screen.ShowSubtitle("~b~ЗАПУСК!", 700);
            _grabbed = null;
        }
    }

    private void TryGrab()
    {
        Vector3 start = GameplayCamera.Position;
        Vector3 end = start + GameplayCamera.Direction * 45f;
        RaycastResult hit = World.Raycast(start, end, IntersectFlags.Vehicles | IntersectFlags.Peds | IntersectFlags.Objects, Game.Player.Character);
        if (hit.DidHit && hit.HitEntity != null && hit.HitEntity.Exists())
        {
            _grabbed = hit.HitEntity;
            _holdDistance = Math.Max(4f, Math.Min(18f, start.DistanceTo(_grabbed.Position)));
            GTA.UI.Screen.ShowSubtitle("~g~Объект захвачен! ~w~Q — выстрелить, E — отпустить", 1600);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled || _grabbed == null) return;
        if (!_grabbed.Exists())
        {
            _grabbed = null;
            return;
        }

        Vector3 target = GameplayCamera.Position + GameplayCamera.Direction * _holdDistance;
        Vector3 diff = target - _grabbed.Position;
        _grabbed.Velocity = diff * 9f;
        _grabbed.HasGravity = false;

        if (Game.IsKeyPressed(Keys.PageUp)) _holdDistance = Math.Min(30f, _holdDistance + 0.35f);
        if (Game.IsKeyPressed(Keys.PageDown)) _holdDistance = Math.Max(3.5f, _holdDistance - 0.35f);
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (_grabbed != null && _grabbed.Exists())
        {
            _grabbed.HasGravity = true;
            _grabbed = null;
        }
    }
}
""",
    },
    "iron_man_flight": {
        "filename": "Carbon_IronManFlight.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonIronManFlight : Script
{
    private bool _flying;

    public CarbonIronManFlight()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.I)
        {
            _flying = !_flying;
            Ped ped = Game.Player.Character;
            if (!_flying)
            {
                StopFlight(ped);
                Notification.Show("~b~[Carbon]~w~ Полёт Железного Человека: ~r~ВЫКЛ");
            }
            else
            {
                ped.IsInvincible = true;
                ped.HasGravity = false;
                Notification.Show("~b~[Carbon]~w~ Полёт: ~g~ВКЛ~w~ (WASD, Space ↑, Shift турбо, E репульсор, R ракета)");
            }
        }
        else if (_flying && e.KeyCode == Keys.E)
        {
            FireBlast(1, 2.0f);
        }
        else if (_flying && e.KeyCode == Keys.R)
        {
            FireBlast(4, 3.0f);
        }
    }

    private void FireBlast(int explosionType, float radius)
    {
        Vector3 start = GameplayCamera.Position + GameplayCamera.Direction * 2f;
        Vector3 end = start + GameplayCamera.Direction * 120f;
        RaycastResult hit = World.Raycast(start, end, IntersectFlags.Everything, Game.Player.Character);
        Vector3 target = hit.DidHit ? hit.HitPosition : end;
        Function.Call(Hash.ADD_EXPLOSION, target.X, target.Y, target.Z, explosionType, radius, true, false, 1.0f);
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_flying) return;
        Ped ped = Game.Player.Character;
        if (ped.IsInVehicle())
        {
            StopFlight(ped);
            _flying = false;
            return;
        }

        ped.IsInvincible = true;
        ped.HasGravity = false;
        Vector3 camDir = GameplayCamera.Direction;
        Vector3 right = Vector3.Cross(camDir, Vector3.WorldUp);
        if (right.LengthSquared() > 0.0001f) right.Normalize();

        Vector3 vel = Vector3.Zero;
        float speed = Game.IsKeyPressed(Keys.ShiftKey) ? 62f : 26f;

        if (Game.IsKeyPressed(Keys.W)) vel += camDir * speed;
        if (Game.IsKeyPressed(Keys.S)) vel -= camDir * speed;
        if (Game.IsKeyPressed(Keys.D)) vel += right * speed;
        if (Game.IsKeyPressed(Keys.A)) vel -= right * speed;
        if (Game.IsKeyPressed(Keys.Space)) vel += Vector3.WorldUp * (speed * 0.7f);
        if (Game.IsKeyPressed(Keys.LMenu)) vel -= Vector3.WorldUp * (speed * 0.7f);

        ped.Velocity = vel;
        float heading = GameplayCamera.Rotation.Z;
        ped.Heading = heading;
    }

    private void StopFlight(Ped ped)
    {
        if (ped != null && ped.Exists())
        {
            ped.HasGravity = true;
            ped.IsInvincible = false;
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        StopFlight(Game.Player.Character);
    }
}
""",
    },
    "matrix_bullet_time": {
        "filename": "Carbon_MatrixBulletTime.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonMatrixBulletTime : Script
{
    private bool _active;

    public CarbonMatrixBulletTime()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.KeyCode == Keys.CapsLock)
        {
            _active = !_active;
            if (_active)
            {
                Function.Call(Hash.SET_TIME_SCALE, 0.28f);
                Function.Call(Hash.SET_TIMECYCLE_MODIFIER, "NG_filmic03");
                Function.Call(Hash.SET_TIMECYCLE_MODIFIER_STRENGTH, 0.65f);
                GTA.UI.Screen.ShowSubtitle("~g~MATRIX BULLET TIME: 0.28x", 1500);
            }
            else
            {
                ResetState();
                GTA.UI.Screen.ShowSubtitle("~w~Обычное время: 1.0x", 1000);
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_active) return;
        Function.Call(Hash.SET_TIME_SCALE, 0.28f);
        Function.Call(Hash.RESTORE_PLAYER_STAMINA, Game.Player.Handle, 1.0f);
    }

    private void ResetState()
    {
        Function.Call(Hash.SET_TIME_SCALE, 1.0f);
        Function.Call(Hash.CLEAR_TIMECYCLE_MODIFIER);
    }

    private void OnAborted(object sender, EventArgs e)
    {
        ResetState();
    }
}
""",
    },
    "blink_teleport": {
        "filename": "Carbon_BlinkTeleport.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonBlinkTeleport : Script
{
    public CarbonBlinkTeleport()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.T)
        {
            TeleportToWaypoint();
        }
        else if (e.Control && e.KeyCode == Keys.X)
        {
            BlinkForward();
        }
    }

    private void TeleportToWaypoint()
    {
        Blip wp = World.WaypointBlip;
        if (wp == null || !wp.Exists())
        {
            Notification.Show("~b~[Carbon]~w~ Сначала поставьте метку на карте!");
            return;
        }
        Vector3 pos = wp.Position;
        float z = World.GetGroundHeight(new Vector2(pos.X, pos.Y));
        if (z < 1f) z = pos.Z + 50f;
        MovePlayer(new Vector3(pos.X, pos.Y, z + 1.2f));
        Notification.Show("~b~[Carbon]~w~ Телепортация на метку выполнена!");
    }

    private void BlinkForward()
    {
        Vector3 start = GameplayCamera.Position;
        Vector3 dir = GameplayCamera.Direction;
        RaycastResult hit = World.Raycast(start, start + dir * 220f, IntersectFlags.Map | IntersectFlags.Vehicles, Game.Player.Character);
        Vector3 target = hit.DidHit ? hit.HitPosition + new Vector3(0f, 0f, 1.2f) : start + dir * 35f;
        MovePlayer(target);
        GTA.UI.Screen.ShowSubtitle("~b~BLINK!", 500);
    }

    private void MovePlayer(Vector3 target)
    {
        Ped ped = Game.Player.Character;
        if (ped.IsInVehicle() && ped.CurrentVehicle != null && ped.CurrentVehicle.Exists())
        {
            ped.CurrentVehicle.Position = target;
        }
        else
        {
            ped.Position = target;
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "god_mode_infinity": {
        "filename": "Carbon_GodModeInfinity.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonGodModeInfinity : Script
{
    private bool _enabled;

    public CarbonGodModeInfinity()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.KeyCode == Keys.F9)
        {
            _enabled = !_enabled;
            if (!_enabled)
            {
                ResetState();
                Notification.Show("~b~[Carbon]~w~ Режим Бога: ~r~ВЫКЛ");
            }
            else
            {
                Notification.Show("~b~[Carbon]~w~ Режим Бога: ~g~ВКЛ~w~ (Бессмертие, бесконечные патроны, без розыска)");
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        ped.IsInvincible = true;
        ped.Health = ped.MaxHealth;
        ped.Armor = 100;
        Game.Player.WantedLevel = 0;
        Function.Call(Hash.SET_PED_INFINITE_AMMO_CLIP, ped.Handle, true);
        Function.Call(Hash.RESTORE_PLAYER_STAMINA, Game.Player.Handle, 1.0f);

        if (ped.IsInVehicle() && ped.CurrentVehicle != null && ped.CurrentVehicle.Exists())
        {
            Vehicle veh = ped.CurrentVehicle;
            veh.IsInvincible = true;
            if (veh.Health < veh.MaxHealth)
            {
                veh.Repair();
            }
        }
    }

    private void ResetState()
    {
        Ped ped = Game.Player.Character;
        if (ped != null && ped.Exists())
        {
            ped.IsInvincible = false;
            Function.Call(Hash.SET_PED_INFINITE_AMMO_CLIP, ped.Handle, false);
            if (ped.IsInVehicle() && ped.CurrentVehicle != null && ped.CurrentVehicle.Exists())
                ped.CurrentVehicle.IsInvincible = false;
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        ResetState();
    }
}
""",
    },
    "vehicle_cannon": {
        "filename": "Carbon_VehicleCannon.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonVehicleCannon : Script
{
    private bool _enabled;
    private int _lastShot;
    private readonly Random _rng = new Random();
    private readonly VehicleHash[] _pool = new[]
    {
        VehicleHash.Zentorno,
        VehicleHash.Adder,
        VehicleHash.T20,
        VehicleHash.Rhino,
        VehicleHash.Insurgent,
        VehicleHash.Trash,
        VehicleHash.Bus,
        VehicleHash.Phantom,
        VehicleHash.Police3,
        VehicleHash.Monster
    };

    public CarbonVehicleCannon()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.V)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Пушка Машинами: ~g~ВКЛ~w~ (Стреляй из любого оружия!)"
                : "~b~[Carbon]~w~ Пушка Машинами: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (ped.IsShooting && Game.GameTime - _lastShot > 260)
        {
            _lastShot = Game.GameTime;
            Vector3 dir = GameplayCamera.Direction;
            Vector3 spawnPos = GameplayCamera.Position + dir * 7f;
            Model model = new Model(_pool[_rng.Next(_pool.Length)]);
            model.Request(500);
            if (model.IsLoaded)
            {
                Vehicle veh = World.CreateVehicle(model, spawnPos, GameplayCamera.Rotation.Z);
                if (veh != null && veh.Exists())
                {
                    veh.Velocity = dir * 92f;
                    veh.MarkAsNoLongerNeeded();
                }
                model.MarkAsNoLongerNeeded();
            }
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "black_hole_gun": {
        "filename": "Carbon_BlackHoleGun.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonBlackHoleGun : Script
{
    private bool _enabled;
    private bool _vortexActive;
    private Vector3 _center;
    private int _vortexStart;

    public CarbonBlackHoleGun()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.B)
        {
            _enabled = !_enabled;
            if (!_enabled) _vortexActive = false;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Чёрная Дыра: ~g~ВКЛ~w~ (Выстрел создаёт воронку на 10 сек!)"
                : "~b~[Carbon]~w~ Чёрная Дыра: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (ped.IsShooting)
        {
            RaycastResult hit = World.Raycast(GameplayCamera.Position, GameplayCamera.Position + GameplayCamera.Direction * 120f, IntersectFlags.Everything, ped);
            if (hit.DidHit)
            {
                _center = hit.HitPosition + new Vector3(0f, 0f, 6.5f);
                _vortexActive = true;
                _vortexStart = Game.GameTime;
                GTA.UI.Screen.ShowSubtitle("~p~ЧЁРНАЯ ДЫРА АКТИВИРОВАНА!", 1400);
            }
        }

        if (!_vortexActive) return;
        int elapsed = Game.GameTime - _vortexStart;
        if (elapsed > 10000)
        {
            Function.Call(Hash.ADD_EXPLOSION, _center.X, _center.Y, _center.Z, 2, 4.0f, true, false, 1.5f);
            _vortexActive = false;
            return;
        }

        foreach (Vehicle v in World.GetNearbyVehicles(_center, 65f))
        {
            if (v != null && v.Exists() && v != ped.CurrentVehicle)
            {
                Vector3 toCenter = _center - v.Position;
                float dist = toCenter.Length();
                if (dist > 1f)
                {
                    toCenter.Normalize();
                    v.ApplyForce(toCenter * 36f + Vector3.WorldUp * 8f);
                }
            }
        }

        foreach (Ped p in World.GetNearbyPeds(_center, 45f))
        {
            if (p != null && p.Exists() && p != ped)
            {
                p.Ragdoll(500);
                Vector3 toCenter = _center - p.Position;
                toCenter.Normalize();
                p.ApplyForce(toCenter * 24f + Vector3.WorldUp * 6f);
            }
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        _vortexActive = false;
    }
}
""",
    },
    "thor_lightning": {
        "filename": "Carbon_ThorLightning.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonThorLightning : Script
{
    private bool _enabled;

    public CarbonThorLightning()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.L)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Молот Тора: ~g~ВКЛ~w~ (Наведи прицел и нажми E!)"
                : "~b~[Carbon]~w~ Молот Тора: ~r~ВЫКЛ");
        }
        else if (_enabled && e.KeyCode == Keys.E)
        {
            Strike();
        }
    }

    private void Strike()
    {
        Vector3 start = GameplayCamera.Position;
        Vector3 end = start + GameplayCamera.Direction * 180f;
        RaycastResult hit = World.Raycast(start, end, IntersectFlags.Everything, Game.Player.Character);
        Vector3 target = hit.DidHit ? hit.HitPosition : end;

        Function.Call(Hash.SET_WEATHER_TYPE_NOW_PERSIST, "THUNDER");
        Function.Call(Hash.FORCE_LIGHTNING_FLASH);
        Function.Call(Hash.ADD_EXPLOSION, target.X, target.Y, target.Z, 29, 3.0f, true, false, 1.5f);
        Function.Call(Hash.ADD_EXPLOSION, target.X, target.Y, target.Z + 0.5f, 2, 2.2f, true, false, 1.0f);
        GTA.UI.Screen.ShowSubtitle("~b~ГРОМОВЕРЖЕЦ!", 900);
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "explosive_ammo": {
        "filename": "Carbon_ExplosiveAmmo.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonExplosiveAmmo : Script
{
    private int _mode; // 0 off, 1 explosive, 2 fire, 3 both

    public CarbonExplosiveAmmo()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.E)
        {
            _mode = (_mode + 1) % 4;
            string label = _mode == 1 ? "~r~Разрывные патроны"
                : _mode == 2 ? "~o~Огненные патроны"
                : _mode == 3 ? "~p~АДСКАЯ СМЕСЬ (Огонь + Взрыв)"
                : "~w~Обычные патроны (ВЫКЛ)";
            GTA.UI.Screen.ShowSubtitle("~b~[Carbon]~w~ " + label, 1600);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_mode == 0) return;
        int handle = Game.Player.Handle;
        if (_mode == 1 || _mode == 3)
            Function.Call(Hash.SET_EXPLOSIVE_AMMO_THIS_FRAME, handle);
        if (_mode == 2 || _mode == 3)
            Function.Call(Hash.SET_FIRE_AMMO_THIS_FRAME, handle);
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "orbital_airstrike": {
        "filename": "Carbon_OrbitalAirstrike.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonOrbitalAirstrike : Script
{
    private readonly Random _rng = new Random();

    public CarbonOrbitalAirstrike()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.O)
        {
            Vector3 start = GameplayCamera.Position;
            Vector3 end = start + GameplayCamera.Direction * 250f;
            RaycastResult hit = World.Raycast(start, end, IntersectFlags.Everything, Game.Player.Character);
            Vector3 target = hit.DidHit ? hit.HitPosition : start + GameplayCamera.Direction * 60f;
            CallBarrage(target);
        }
    }

    private void CallBarrage(Vector3 center)
    {
        Notification.Show("~r~[ORBITAL]~w~ Орбитальный удар подтверждён!");
        for (int i = 0; i < 6; i++)
        {
            float ox = (float)(_rng.NextDouble() * 14.0 - 7.0);
            float oy = (float)(_rng.NextDouble() * 14.0 - 7.0);
            Vector3 impact = new Vector3(center.X + ox, center.Y + oy, center.Z);
            Function.Call(Hash.ADD_EXPLOSION, impact.X, impact.Y, impact.Z, 4, 3.5f, true, false, 1.4f);
            Wait(160);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "nitro_hyperboost": {
        "filename": "Carbon_NitroHyperboost.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonNitroHyperboost : Script
{
    private bool _enabled = true;

    public CarbonNitroHyperboost()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.N)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Гипер-Нитро: ~g~ВКЛ~w~ (Shift — турбо, Alt — стоп-кран)"
                : "~b~[Carbon]~w~ Гипер-Нитро: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle()) return;
        Vehicle veh = ped.CurrentVehicle;
        if (veh == null || !veh.Exists() || veh.Driver != ped) return;

        if (Game.IsKeyPressed(Keys.ShiftKey))
        {
            float speed = veh.Speed;
            if (speed < 95f)
            {
                Function.Call(Hash.SET_VEHICLE_FORWARD_SPEED, veh.Handle, speed + 1.8f);
                Function.Call(Hash.SET_VEHICLE_MAX_SPEED, veh.Handle, 110f);
            }
        }
        else if (Game.IsKeyPressed(Keys.LMenu))
        {
            Function.Call(Hash.SET_VEHICLE_FORWARD_SPEED, veh.Handle, 0.0f);
        }

        if (veh.IsUpsideDown)
        {
            veh.Rotation = new Vector3(0f, 0f, veh.Rotation.Z);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "flying_jumping_cars": {
        "filename": "Carbon_FlyingJumpingCars.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonFlyingJumpingCars : Script
{
    private bool _enabled;
    private int _lastJump;

    public CarbonFlyingJumpingCars()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.J)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Летающие Авто: ~g~ВКЛ~w~ (Space — прыжок, Shift — полёт!)"
                : "~b~[Carbon]~w~ Летающие Авто: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle()) return;
        Vehicle veh = ped.CurrentVehicle;
        if (veh == null || !veh.Exists() || veh.Driver != ped) return;

        if (Game.IsKeyPressed(Keys.Space) && Game.GameTime - _lastJump > 350)
        {
            _lastJump = Game.GameTime;
            veh.ApplyForce(new Vector3(0f, 0f, 22f));
        }

        if (Game.IsKeyPressed(Keys.ShiftKey) && veh.IsInAir)
        {
            Vector3 dir = GameplayCamera.Direction;
            veh.Velocity = dir * 58f + Vector3.WorldUp * 4f;
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "hypercar_spawner": {
        "filename": "Carbon_HypercarSpawner.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonHypercarSpawner : Script
{
    private int _index;
    private readonly string[] _names = new[]
    {
        "Zentorno", "T20", "Adder", "Oppressor Mk II", "Deluxo",
        "Vigilante", "Shotaro", "Lazer Jet", "Rhino Tank", "Insurgent"
    };
    private readonly VehicleHash[] _hashes = new[]
    {
        VehicleHash.Zentorno, VehicleHash.T20, VehicleHash.Adder, VehicleHash.Oppressor2, VehicleHash.Deluxo,
        VehicleHash.Vigilante, VehicleHash.Shotaro, VehicleHash.Lazer, VehicleHash.Rhino, VehicleHash.Insurgent
    };

    public CarbonHypercarSpawner()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.KeyCode == Keys.F6)
        {
            SpawnCurrent();
        }
        else if (e.KeyCode == Keys.OemOpenBrackets)
        {
            _index = (_index - 1 + _hashes.Length) % _hashes.Length;
            GTA.UI.Screen.ShowSubtitle("~b~Авто: ~w~" + _names[_index] + " (F6 — заспавнить)", 1400);
        }
        else if (e.KeyCode == Keys.OemCloseBrackets)
        {
            _index = (_index + 1) % _hashes.Length;
            GTA.UI.Screen.ShowSubtitle("~b~Авто: ~w~" + _names[_index] + " (F6 — заспавнить)", 1400);
        }
    }

    private void SpawnCurrent()
    {
        Ped ped = Game.Player.Character;
        Model model = new Model(_hashes[_index]);
        model.Request(1000);
        if (!model.IsLoaded)
        {
            Notification.Show("~r~[Carbon]~w~ Не удалось загрузить модель: " + _names[_index]);
            return;
        }
        Vector3 pos = ped.Position + ped.ForwardVector * 5.5f + Vector3.WorldUp * 0.5f;
        Vehicle veh = World.CreateVehicle(model, pos, ped.Heading);
        if (veh != null && veh.Exists())
        {
            veh.Mods.InstallModKit();
            veh.IsInvincible = true;
            ped.SetIntoVehicle(veh, VehicleSeat.Driver);
            Notification.Show("~b~[Carbon]~w~ Заспавнен: ~g~" + _names[_index] + "~w~ ([ / ] — сменить)");
        }
        model.MarkAsNoLongerNeeded();
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "drift_king": {
        "filename": "Carbon_DriftKing.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonDriftKing : Script
{
    private bool _enabled;

    public CarbonDriftKing()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D)
        {
            _enabled = !_enabled;
            if (!_enabled && Game.Player.Character.IsInVehicle())
            {
                Function.Call(Hash.SET_VEHICLE_REDUCE_GRIP, Game.Player.Character.CurrentVehicle.Handle, false);
            }
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Drift King: ~g~ВКЛ~w~ (Дрифт-физика активирована!)"
                : "~b~[Carbon]~w~ Drift King: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle()) return;
        Vehicle veh = ped.CurrentVehicle;
        if (veh == null || !veh.Exists() || veh.Driver != ped) return;

        bool drifting = Game.IsKeyPressed(Keys.ShiftKey) || Game.IsKeyPressed(Keys.Space) ||
                        ((Game.IsKeyPressed(Keys.A) || Game.IsKeyPressed(Keys.D)) && veh.Speed > 8f);
        Function.Call(Hash.SET_VEHICLE_REDUCE_GRIP, veh.Handle, drifting);
        if (drifting && Game.IsKeyPressed(Keys.W))
        {
            Function.Call(Hash.SET_VEHICLE_FORWARD_SPEED, veh.Handle, veh.Speed + 0.12f);
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Ped ped = Game.Player.Character;
        if (ped != null && ped.Exists() && ped.IsInVehicle() && ped.CurrentVehicle != null)
            Function.Call(Hash.SET_VEHICLE_REDUCE_GRIP, ped.CurrentVehicle.Handle, false);
    }
}
""",
    },
    "rgb_neon_chameleon": {
        "filename": "Carbon_RGBNeonChameleon.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonRGBNeonChameleon : Script
{
    private bool _enabled;
    private float _hue;

    public CarbonRGBNeonChameleon()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.R)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ RGB Неон и Хамелеон: ~g~ВКЛ"
                : "~b~[Carbon]~w~ RGB Неон и Хамелеон: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle()) return;
        Vehicle veh = ped.CurrentVehicle;
        if (veh == null || !veh.Exists()) return;

        _hue = (_hue + 0.012f) % 1.0f;
        int r, g, b;
        HsvToRgb(_hue, 1f, 1f, out r, out g, out b);

        for (int i = 0; i < 4; i++)
            Function.Call(Hash.SET_VEHICLE_NEON_ENABLED, veh.Handle, i, true);
        Function.Call(Hash.SET_VEHICLE_NEON_COLOUR, veh.Handle, r, g, b);
        Function.Call(Hash.SET_VEHICLE_CUSTOM_PRIMARY_COLOUR, veh.Handle, r, g, b);
        Function.Call(Hash.SET_VEHICLE_CUSTOM_SECONDARY_COLOUR, veh.Handle, b, r, g);
    }

    private static void HsvToRgb(float h, float s, float v, out int r, out int g, out int b)
    {
        float i = (float)Math.Floor(h * 6f);
        float f = h * 6f - i;
        float p = v * (1f - s);
        float q = v * (1f - f * s);
        float t = v * (1f - (1f - f) * s);
        float rf = 0, gf = 0, bf = 0;
        switch ((int)i % 6)
        {
            case 0: rf = v; gf = t; bf = p; break;
            case 1: rf = q; gf = v; bf = p; break;
            case 2: rf = p; gf = v; bf = t; break;
            case 3: rf = p; gf = q; bf = v; break;
            case 4: rf = t; gf = p; bf = v; break;
            case 5: rf = v; gf = p; bf = q; break;
        }
        r = (int)(rf * 255f);
        g = (int)(gf * 255f);
        b = (int)(bf * 255f);
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "ramp_smash_mode": {
        "filename": "Carbon_RampSmashMode.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonRampSmashMode : Script
{
    private bool _enabled;

    public CarbonRampSmashMode()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.M)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~b~[Carbon]~w~ Таран-Рампа: ~g~ВКЛ~w~ (Все машины отлетают в космос!)"
                : "~b~[Carbon]~w~ Таран-Рампа: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle()) return;
        Vehicle veh = ped.CurrentVehicle;
        if (veh == null || !veh.Exists() || veh.Driver != ped) return;

        veh.IsInvincible = true;
        foreach (Vehicle other in World.GetNearbyVehicles(veh.Position, 7.5f))
        {
            if (other != null && other.Exists() && other != veh && other.Position.DistanceTo(veh.Position) < 6.2f)
            {
                Vector3 dir = other.Position - veh.Position;
                if (dir.LengthSquared() > 0.01f) dir.Normalize();
                other.Velocity = dir * 32f + Vector3.WorldUp * 26f;
            }
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (Game.Player.Character != null && Game.Player.Character.IsInVehicle())
            Game.Player.Character.CurrentVehicle.IsInvincible = false;
    }
}
""",
    },
    "zombie_apocalypse": {
        "filename": "Carbon_ZombieApocalypse.cs",
        "source": r"""using System;
using System.Collections.Generic;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonZombieApocalypse : Script
{
    private bool _enabled;
    private int _lastPulse;
    private readonly HashSet<int> _converted = new HashSet<int>();

    public CarbonZombieApocalypse()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.Z)
        {
            _enabled = !_enabled;
            if (!_enabled)
            {
                Function.Call(Hash.SET_WEATHER_TYPE_NOW_PERSIST, "EXTRASUNNY");
                _converted.Clear();
                Notification.Show("~b~[Carbon]~w~ Зомби-Апокалипсис: ~r~ВЫКЛ");
            }
            else
            {
                Function.Call(Hash.SET_WEATHER_TYPE_NOW_PERSIST, "FOGGY");
                Notification.Show("~r~[Carbon]~w~ ЗОМБИ-АПОКАЛИПСИС: ~g~ВКЛ~w~ (Выживай!)");
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled || Game.GameTime - _lastPulse < 900) return;
        _lastPulse = Game.GameTime;
        Ped player = Game.Player.Character;

        foreach (Ped p in World.GetNearbyPeds(player.Position, 55f))
        {
            if (p == null || !p.Exists() || p == player || !p.IsAlive || p.IsInVehicle()) continue;
            if (_converted.Add(p.Handle))
            {
                Function.Call(Hash.SET_PED_COMBAT_ATTRIBUTES, p.Handle, 46, true);
                p.Weapons.RemoveAll();
                p.Task.FightAgainst(player);
            }
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        _converted.Clear();
    }
}
""",
    },
    "meteor_shower": {
        "filename": "Carbon_MeteorShower.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonMeteorShower : Script
{
    private bool _enabled;
    private int _lastMeteor;
    private readonly Random _rng = new Random();

    public CarbonMeteorShower()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.K)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~r~[Carbon]~w~ Метеоритный Дождь: ~g~ВКЛ"
                : "~b~[Carbon]~w~ Метеоритный Дождь: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled || Game.GameTime - _lastMeteor < 1400) return;
        _lastMeteor = Game.GameTime;
        Vector3 p = Game.Player.Character.Position;
        float ox = (float)(_rng.NextDouble() * 90.0 - 45.0);
        float oy = (float)(_rng.NextDouble() * 90.0 - 45.0);
        if (Math.Abs(ox) < 10f && Math.Abs(oy) < 10f) ox = 18f;
        float gz = World.GetGroundHeight(new Vector2(p.X + ox, p.Y + oy));
        if (gz < 1f) gz = p.Z;
        Function.Call(Hash.ADD_EXPLOSION, p.X + ox, p.Y + oy, gz, 2, 3.8f, true, false, 1.3f);
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "bodyguard_squad": {
        "filename": "Carbon_BodyguardSquad.cs",
        "source": r"""using System;
using System.Collections.Generic;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonBodyguardSquad : Script
{
    private readonly List<Ped> _squad = new List<Ped>();

    public CarbonBodyguardSquad()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.F7)
        {
            ClearSquad();
            Notification.Show("~b~[Carbon]~w~ Отряд охраны распущен.");
        }
        else if (e.KeyCode == Keys.F7)
        {
            SpawnSquad();
        }
    }

    private void SpawnSquad()
    {
        ClearSquad();
        Ped player = Game.Player.Character;
        PedGroup group = player.PedGroup;
        Model model = new Model(PedHash.Swat01SMY);
        model.Request(1000);
        if (!model.IsLoaded)
        {
            Notification.Show("~r~[Carbon]~w~ Не удалось загрузить модель охраны.");
            return;
        }

        WeaponHash[] loadouts = new[] { WeaponHash.Minigun, WeaponHash.CarbineRifleMk2, WeaponHash.CombatMG, WeaponHash.RPG };
        for (int i = 0; i < 4; i++)
        {
            Vector3 pos = player.Position + player.RightVector * ((i - 1.5f) * 2.1f) - player.ForwardVector * 2.5f;
            Ped guard = World.CreatePed(model, pos);
            if (guard != null && guard.Exists())
            {
                guard.IsInvincible = true;
                guard.Armor = 100;
                guard.Weapons.Give(loadouts[i], 9999, true, true);
                group.Add(guard, false);
                Function.Call(Hash.SET_PED_COMBAT_ABILITY, guard.Handle, 2);
                _squad.Add(guard);
            }
        }
        model.MarkAsNoLongerNeeded();
        Notification.Show("~b~[Carbon]~w~ Элитный отряд SWAT (4 бойца) прибыл!");
    }

    private void ClearSquad()
    {
        foreach (Ped p in _squad)
        {
            if (p != null && p.Exists()) p.Delete();
        }
        _squad.Clear();
    }

    private void OnAborted(object sender, EventArgs e)
    {
        ClearSquad();
    }
}
""",
    },
    "moon_zero_gravity": {
        "filename": "Carbon_MoonZeroGravity.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonMoonZeroGravity : Script
{
    private int _level; // 0 normal, 1 moon, 2 zero-g float

    public CarbonMoonZeroGravity()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.U)
        {
            _level = (_level + 1) % 3;
            Function.Call(Hash.SET_GRAVITY_LEVEL, _level);
            string msg = _level == 1 ? "~b~Лунная гравитация"
                : _level == 2 ? "~p~НЕВЕСОМОСТЬ (Zero-G)"
                : "~w~Обычная гравитация";
            GTA.UI.Screen.ShowSubtitle("~b~[Carbon]~w~ " + msg, 1600);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_level != 2) return;
        Ped player = Game.Player.Character;
        foreach (Vehicle v in World.GetNearbyVehicles(player.Position, 45f))
        {
            if (v != null && v.Exists() && v != player.CurrentVehicle)
            {
                v.ApplyForce(new Vector3(0f, 0f, 0.25f));
            }
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Function.Call(Hash.SET_GRAVITY_LEVEL, 0);
    }
}
""",
    },
    "crazy_traffic": {
        "filename": "Carbon_CrazyTraffic.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonCrazyTraffic : Script
{
    private bool _enabled;
    private int _lastPulse;

    public CarbonCrazyTraffic()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.Y)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled
                ? "~r~[Carbon]~w~ Безумный Трафик: ~g~ВКЛ~w~ (Водители сошли с ума!)"
                : "~b~[Carbon]~w~ Безумный Трафик: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled || Game.GameTime - _lastPulse < 800) return;
        _lastPulse = Game.GameTime;
        Ped player = Game.Player.Character;

        foreach (Vehicle v in World.GetNearbyVehicles(player.Position, 65f))
        {
            if (v == null || !v.Exists() || v == player.CurrentVehicle) continue;
            Ped driver = v.Driver;
            if (driver != null && driver.Exists() && driver != player)
            {
                Function.Call(Hash.SET_DRIVER_ABILITY, driver.Handle, 1.0f);
                Function.Call(Hash.SET_DRIVER_AGGRESSIVENESS, driver.Handle, 1.0f);
                Function.Call(Hash.SET_DRIVE_TASK_CRUISE_SPEED, driver.Handle, 68.0f);
                Function.Call(Hash.SET_VEHICLE_FORWARD_SPEED, v.Handle, Math.Min(65f, v.Speed + 18f));
            }
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "money_rain": {
        "filename": "Carbon_MoneyRain.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonMoneyRain : Script
{
    private readonly Random _rng = new Random();

    public CarbonMoneyRain()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.P)
        {
            Game.Player.Money += 10000000;
            Vector3 p = Game.Player.Character.Position;
            for (int i = 0; i < 8; i++)
            {
                float ox = (float)(_rng.NextDouble() * 5.0 - 2.5);
                float oy = (float)(_rng.NextDouble() * 5.0 - 2.5);
                Function.Call(Hash.CREATE_AMBIENT_PICKUP, 0xCE6FDD6B, p.X + ox, p.Y + oy, p.Z + 1.5f, 0, 25000, 0x113FD533, false, true);
            }
            Notification.Show("~g~[Carbon]~w~ +$10,000,000 и дождь из денег!");
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "weather_time_master": {
        "filename": "Carbon_WeatherTimeMaster.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonWeatherTimeMaster : Script
{
    private int _weatherIdx;
    private bool _freezeTime;
    private readonly string[] _weathers = new[]
    {
        "EXTRASUNNY", "CLEAR", "RAIN", "THUNDER", "FOGGY", "XMAS", "OVERCAST"
    };
    private readonly string[] _labels = new[]
    {
        "Майами Солнце", "Ясно", "Неоновый Дождь", "Гроза", "Нуар Туман", "Зима / Снег", "Кино-Пасмурно"
    };

    public CarbonWeatherTimeMaster()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.F10)
        {
            _freezeTime = !_freezeTime;
            Notification.Show(_freezeTime
                ? "~b~[Carbon]~w~ Время заморожено"
                : "~b~[Carbon]~w~ Ход времени восстановлен");
        }
        else if (e.KeyCode == Keys.F10)
        {
            _weatherIdx = (_weatherIdx + 1) % _weathers.Length;
            Function.Call(Hash.SET_WEATHER_TYPE_NOW_PERSIST, _weathers[_weatherIdx]);
            GTA.UI.Screen.ShowSubtitle("~b~Погода: ~w~" + _labels[_weatherIdx], 1600);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_freezeTime)
        {
            Function.Call(Hash.PAUSE_CLOCK, true);
        }
        else
        {
            Function.Call(Hash.PAUSE_CLOCK, false);
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Function.Call(Hash.PAUSE_CLOCK, false);
    }
}
""",
    },
}

from .builtin_mods_extra import EXTRA_CS_MODS

BUILTIN_CS_MODS.update(EXTRA_CS_MODS)

