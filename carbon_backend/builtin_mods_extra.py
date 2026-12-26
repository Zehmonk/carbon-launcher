"""40 additional genuine, compilable ScriptHookVDotNet3 C# mods for Carbon Launcher v1.1.0."""

from __future__ import annotations

from typing import Dict

EXTRA_CS_MODS: Dict[str, Dict[str, str]] = {
    # ─── 15 REALISM & IMMERSION MODS ─────────────────────────────────────────
    "cruise_control": {
        "filename": "Carbon_CruiseControl.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonCruiseControl : Script
{
    private bool _active;
    private float _targetSpeed;

    public CarbonCruiseControl()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D1)
        {
            Ped ped = Game.Player.Character;
            if (!ped.IsInVehicle())
            {
                Notification.Show("~b~[Carbon]~w~ Сядьте в авто для круиз-контроля.");
                return;
            }
            _active = !_active;
            if (_active)
            {
                _targetSpeed = Math.Max(8f, ped.CurrentVehicle.Speed);
                int kmh = (int)(_targetSpeed * 3.6f);
                GTA.UI.Screen.ShowSubtitle("~w~Круиз-контроль: ~g~" + kmh + " км/ч", 1600);
            }
            else
            {
                GTA.UI.Screen.ShowSubtitle("~w~Круиз-контроль: ~r~ВЫКЛ", 1200);
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_active) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle() || ped.CurrentVehicle.Driver != ped)
        {
            _active = false;
            return;
        }
        if (Game.IsKeyPressed(Keys.S) || Game.IsKeyPressed(Keys.Space))
        {
            _active = false;
            GTA.UI.Screen.ShowSubtitle("~w~Круиз-контроль сброшен", 900);
            return;
        }
        Function.Call(Hash.SET_VEHICLE_FORWARD_SPEED, ped.CurrentVehicle.Handle, _targetSpeed);
    }

    private void OnAborted(object sender, EventArgs e) { _active = false; }
}
""",
    },
    "turn_signals": {
        "filename": "Carbon_TurnSignals.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonTurnSignals : Script
{
    private bool _left;
    private bool _right;

    public CarbonTurnSignals()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control || e.Shift) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle() || ped.CurrentVehicle.Driver != ped) return;
        Vehicle veh = ped.CurrentVehicle;

        if (e.KeyCode == Keys.J)
        {
            _left = !_left;
            _right = false;
            Apply(veh);
        }
        else if (e.KeyCode == Keys.K)
        {
            _right = !_right;
            _left = false;
            Apply(veh);
        }
        else if (e.KeyCode == Keys.Back)
        {
            bool hazard = !(_left && _right);
            _left = hazard;
            _right = hazard;
            Apply(veh);
            GTA.UI.Screen.ShowSubtitle(hazard ? "~y~Аварийка: ВКЛ" : "~w~Аварийка: ВЫКЛ", 1000);
        }
    }

    private void Apply(Vehicle veh)
    {
        Function.Call(Hash.SET_VEHICLE_INDICATOR_LIGHTS, veh.Handle, 1, _left);
        Function.Call(Hash.SET_VEHICLE_INDICATOR_LIGHTS, veh.Handle, 0, _right);
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Ped ped = Game.Player.Character;
        if (ped != null && ped.Exists() && ped.IsInVehicle() && ped.CurrentVehicle != null)
        {
            Function.Call(Hash.SET_VEHICLE_INDICATOR_LIGHTS, ped.CurrentVehicle.Handle, 0, false);
            Function.Call(Hash.SET_VEHICLE_INDICATOR_LIGHTS, ped.CurrentVehicle.Handle, 1, false);
        }
    }
}
""",
    },
    "engine_doors_control": {
        "filename": "Carbon_EngineDoorsControl.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonEngineDoorsControl : Script
{
    private bool _engineOn = true;
    private bool _doorsOpen;

    public CarbonEngineDoorsControl()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        Ped ped = Game.Player.Character;
        Vehicle veh = ped.IsInVehicle() ? ped.CurrentVehicle : ped.LastVehicle;
        if (veh == null || !veh.Exists()) return;

        if (e.Control && e.KeyCode == Keys.D2)
        {
            _engineOn = !_engineOn;
            Function.Call(Hash.SET_VEHICLE_ENGINE_ON, veh.Handle, _engineOn, true, true);
            GTA.UI.Screen.ShowSubtitle(_engineOn ? "~g~Двигатель запущен" : "~r~Двигатель заглушен", 1100);
        }
        else if (e.Shift && e.KeyCode == Keys.D2)
        {
            _doorsOpen = !_doorsOpen;
            if (_doorsOpen)
            {
                veh.Doors[VehicleDoorIndex.Hood].Open();
                veh.Doors[VehicleDoorIndex.Trunk].Open();
                veh.Doors[VehicleDoorIndex.FrontLeftDoor].Open();
                veh.Doors[VehicleDoorIndex.FrontRightDoor].Open();
            }
            else
            {
                veh.Doors[VehicleDoorIndex.Hood].Close();
                veh.Doors[VehicleDoorIndex.Trunk].Close();
                veh.Doors[VehicleDoorIndex.FrontLeftDoor].Close();
                veh.Doors[VehicleDoorIndex.FrontRightDoor].Close();
            }
            GTA.UI.Screen.ShowSubtitle(_doorsOpen ? "~w~Капот, багажник и двери открыты" : "~w~Все двери закрыты", 1200);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "speed_limiter": {
        "filename": "Carbon_SpeedLimiter.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonSpeedLimiter : Script
{
    private int _mode; // 0 off, 1 60, 2 90, 3 130 km/h
    private readonly float[] _limits = new[] { 0f, 16.67f, 25.0f, 36.11f };
    private readonly string[] _labels = new[] { "ВЫКЛ", "60 км/ч", "90 км/ч", "130 км/ч" };

    public CarbonSpeedLimiter()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D3)
        {
            _mode = (_mode + 1) % _limits.Length;
            GTA.UI.Screen.ShowSubtitle("~w~Ограничитель скорости: ~b~" + _labels[_mode], 1400);
            Ped ped = Game.Player.Character;
            if (_mode == 0 && ped.IsInVehicle())
                Function.Call(Hash.SET_VEHICLE_MAX_SPEED, ped.CurrentVehicle.Handle, 0.0f);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_mode == 0) return;
        Ped ped = Game.Player.Character;
        if (ped.IsInVehicle() && ped.CurrentVehicle.Driver == ped)
            Function.Call(Hash.SET_VEHICLE_MAX_SPEED, ped.CurrentVehicle.Handle, _limits[_mode]);
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Ped ped = Game.Player.Character;
        if (ped != null && ped.Exists() && ped.IsInVehicle())
            Function.Call(Hash.SET_VEHICLE_MAX_SPEED, ped.CurrentVehicle.Handle, 0.0f);
    }
}
""",
    },
    "seatbelt_pro": {
        "filename": "Carbon_SeatbeltPro.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonSeatbeltPro : Script
{
    private bool _buckled = true;

    public CarbonSeatbeltPro()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D4)
        {
            _buckled = !_buckled;
            GTA.UI.Screen.ShowSubtitle(_buckled ? "~g~Ремень безопасности: ПРИСТЁГНУТ" : "~r~Ремень безопасности: СНЯТ", 1400);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        Ped ped = Game.Player.Character;
        Function.Call(Hash.SET_PED_CONFIG_FLAG, ped.Handle, 32, !_buckled);
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (Game.Player.Character != null && Game.Player.Character.Exists())
            Function.Call(Hash.SET_PED_CONFIG_FLAG, Game.Player.Character.Handle, 32, true);
    }
}
""",
    },
    "auto_repair_wash": {
        "filename": "Carbon_AutoRepairWash.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.UI;

public class CarbonAutoRepairWash : Script
{
    public CarbonAutoRepairWash()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.KeyCode == Keys.F11)
        {
            Ped ped = Game.Player.Character;
            Vehicle veh = ped.IsInVehicle() ? ped.CurrentVehicle : ped.LastVehicle;
            if (veh == null || !veh.Exists())
            {
                Notification.Show("~b~[Carbon]~w~ Нет машины для ремонта.");
                return;
            }
            veh.Repair();
            veh.DirtLevel = 0f;
            veh.EngineHealth = 1000f;
            veh.BodyHealth = 1000f;
            GTA.UI.Screen.ShowSubtitle("~g~Автомобиль полностью отремонтирован и вымыт!", 1500);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "realistic_damage": {
        "filename": "Carbon_RealisticDamage.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonRealisticDamage : Script
{
    private bool _enabled;

    public CarbonRealisticDamage()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D5)
        {
            _enabled = !_enabled;
            Function.Call(Hash.SET_PLAYER_WEAPON_DAMAGE_MODIFIER, Game.Player.Handle, _enabled ? 2.8f : 1.0f);
            Notification.Show(_enabled ? "~b~[Carbon]~w~ Реалистичный урон оружия (2.8x): ~g~ВКЛ" : "~b~[Carbon]~w~ Реалистичный урон: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_enabled)
            Function.Call(Hash.SET_PLAYER_WEAPON_DAMAGE_MODIFIER, Game.Player.Handle, 2.8f);
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Function.Call(Hash.SET_PLAYER_WEAPON_DAMAGE_MODIFIER, Game.Player.Handle, 1.0f);
    }
}
""",
    },
    "iron_balance": {
        "filename": "Carbon_IronBalance.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.UI;

public class CarbonIronBalance : Script
{
    private bool _enabled;

    public CarbonIronBalance()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D6)
        {
            _enabled = !_enabled;
            Game.Player.Character.CanRagdoll = !_enabled;
            Notification.Show(_enabled ? "~b~[Carbon]~w~ Анти-падение (No Ragdoll): ~g~ВКЛ" : "~b~[Carbon]~w~ Анти-падение: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_enabled) Game.Player.Character.CanRagdoll = false;
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (Game.Player.Character != null && Game.Player.Character.Exists())
            Game.Player.Character.CanRagdoll = true;
    }
}
""",
    },
    "cinematic_drone_cam": {
        "filename": "Carbon_CinematicDroneCam.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonCinematicDroneCam : Script
{
    private bool _active;
    private Camera _cam;
    private Vector3 _rot;

    public CarbonCinematicDroneCam()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.KeyCode == Keys.F12)
        {
            _active = !_active;
            if (_active)
            {
                _rot = GameplayCamera.Rotation;
                _cam = World.CreateCamera(GameplayCamera.Position, _rot, 55f);
                World.RenderingCamera = _cam;
                Notification.Show("~b~[Carbon]~w~ Дрон-камера: ~g~ВКЛ~w~ (WASD, Shift, Space/Alt, стрелки — обзор)");
            }
            else
            {
                DestroyCam();
                Notification.Show("~b~[Carbon]~w~ Дрон-камера: ~r~ВЫКЛ");
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_active || _cam == null || !_cam.Exists()) return;
        float speed = Game.IsKeyPressed(Keys.ShiftKey) ? 2.4f : 0.65f;
        Vector3 fwd = _cam.Direction;
        Vector3 right = Vector3.Cross(fwd, Vector3.WorldUp);
        if (right.LengthSquared() > 0.0001f) right.Normalize();

        Vector3 move = Vector3.Zero;
        if (Game.IsKeyPressed(Keys.W)) move += fwd * speed;
        if (Game.IsKeyPressed(Keys.S)) move -= fwd * speed;
        if (Game.IsKeyPressed(Keys.D)) move += right * speed;
        if (Game.IsKeyPressed(Keys.A)) move -= right * speed;
        if (Game.IsKeyPressed(Keys.Space)) move += Vector3.WorldUp * speed;
        if (Game.IsKeyPressed(Keys.LMenu)) move -= Vector3.WorldUp * speed;

        if (Game.IsKeyPressed(Keys.Left)) _rot.Z += 1.6f;
        if (Game.IsKeyPressed(Keys.Right)) _rot.Z -= 1.6f;
        if (Game.IsKeyPressed(Keys.Up)) _rot.X = Math.Min(85f, _rot.X + 1.2f);
        if (Game.IsKeyPressed(Keys.Down)) _rot.X = Math.Max(-85f, _rot.X - 1.2f);

        _cam.Position += move;
        _cam.Rotation = _rot;
        Function.Call(Hash.HIDE_HUD_AND_RADAR_THIS_FRAME);
    }

    private void DestroyCam()
    {
        if (_cam != null)
        {
            if (_cam.Exists()) _cam.Delete();
            _cam = null;
        }
        World.RenderingCamera = null;
    }

    private void OnAborted(object sender, EventArgs e) { DestroyCam(); }
}
""",
    },
    "realtime_clock": {
        "filename": "Carbon_RealtimeClock.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonRealtimeClock : Script
{
    private bool _enabled;
    private int _lastSync;

    public CarbonRealtimeClock()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D7)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled ? "~b~[Carbon]~w~ Реальное время ПК: ~g~ВКЛ" : "~b~[Carbon]~w~ Реальное время ПК: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled || Game.GameTime - _lastSync < 1500) return;
        _lastSync = Game.GameTime;
        DateTime now = DateTime.Now;
        Function.Call(Hash.NETWORK_OVERRIDE_CLOCK_TIME, now.Hour, now.Minute, now.Second);
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "clean_hud_cinema": {
        "filename": "Carbon_CleanHudCinema.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonCleanHudCinema : Script
{
    private bool _hideHud;

    public CarbonCleanHudCinema()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D8)
        {
            _hideHud = !_hideHud;
            Function.Call(Hash.DISPLAY_RADAR, !_hideHud);
            GTA.UI.Screen.ShowSubtitle(_hideHud ? "~w~Кино-режим: HUD скрыт" : "~w~HUD восстановлен", 1000);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_hideHud)
        {
            Function.Call(Hash.HIDE_HUD_AND_RADAR_THIS_FRAME);
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Function.Call(Hash.DISPLAY_RADAR, true);
    }
}
""",
    },
    "traffic_density_tuner": {
        "filename": "Carbon_TrafficDensityTuner.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonTrafficDensityTuner : Script
{
    private int _mode = 1; // 0 empty, 1 normal, 2 rush hour
    private readonly float[] _mults = new[] { 0.0f, 1.0f, 2.0f };
    private readonly string[] _labels = new[] { "Пустой город (0x)", "Норма (1x)", "Час пик (2x)" };

    public CarbonTrafficDensityTuner()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D9)
        {
            _mode = (_mode + 1) % _mults.Length;
            GTA.UI.Screen.ShowSubtitle("~w~Трафик и пешеходы: ~b~" + _labels[_mode], 1500);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_mode == 1) return;
        float m = _mults[_mode];
        Function.Call(Hash.SET_VEHICLE_DENSITY_MULTIPLIER_THIS_FRAME, m);
        Function.Call(Hash.SET_PED_DENSITY_MULTIPLIER_THIS_FRAME, m);
        Function.Call(Hash.SET_PARKED_VEHICLE_DENSITY_MULTIPLIER_THIS_FRAME, m);
        Function.Call(Hash.SET_RANDOM_VEHICLE_DENSITY_MULTIPLIER_THIS_FRAME, m);
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "skin_switcher": {
        "filename": "Carbon_SkinSwitcher.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.UI;

public class CarbonSkinSwitcher : Script
{
    private int _index;
    private readonly string[] _names = new[] { "Майкл", "Франклин", "Тревор", "SWAT", "Полицейский", "Космонавт", "Пришелец", "Клоун" };
    private readonly PedHash[] _hashes = new[]
    {
        PedHash.Michael, PedHash.Franklin, PedHash.Trevor,
        PedHash.Swat01SMY, PedHash.Cop01SMY, PedHash.Movspace01SMM,
        PedHash.MovAlien01, PedHash.Clown01SMY
    };

    public CarbonSkinSwitcher()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.F6)
        {
            _index = (_index + 1) % _hashes.Length;
            Model model = new Model(_hashes[_index]);
            model.Request(1200);
            if (model.IsLoaded)
            {
                Game.Player.ChangeModel(model);
                model.MarkAsNoLongerNeeded();
                GTA.UI.Screen.ShowSubtitle("~w~Персонаж: ~b~" + _names[_index], 1500);
            }
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "wanted_controller": {
        "filename": "Carbon_WantedController.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.UI;

public class CarbonWantedController : Script
{
    public CarbonWantedController()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.F5)
        {
            Game.Player.WantedLevel = 5;
            GTA.UI.Screen.ShowSubtitle("~r~РОЗЫСК: ★★★★★ (5 звёзд!)", 1600);
        }
        else if (e.KeyCode == Keys.F5)
        {
            Game.Player.WantedLevel = 0;
            GTA.UI.Screen.ShowSubtitle("~g~Розыск полностью сброшен", 1400);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "slow_walk_stance": {
        "filename": "Carbon_SlowWalkStance.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonSlowWalkStance : Script
{
    private bool _enabled;

    public CarbonSlowWalkStance()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Control && e.KeyCode == Keys.D0)
        {
            _enabled = !_enabled;
            Function.Call(Hash.SET_PED_MOVE_RATE_OVERRIDE, Game.Player.Character.Handle, _enabled ? 0.55f : 1.0f);
            GTA.UI.Screen.ShowSubtitle(_enabled ? "~w~Кино-походка: ~g~ВКЛ" : "~w~Кино-походка: ~r~ВЫКЛ", 1200);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_enabled)
            Function.Call(Hash.SET_PED_MOVE_RATE_OVERRIDE, Game.Player.Character.Handle, 0.55f);
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (Game.Player.Character != null && Game.Player.Character.Exists())
            Function.Call(Hash.SET_PED_MOVE_RATE_OVERRIDE, Game.Player.Character.Handle, 1.0f);
    }
}
""",
    },

    # ─── 10 GAMEPLAY, CRIME & RP MODS ────────────────────────────────────────
    "police_patrol_mode": {
        "filename": "Carbon_PolicePatrolMode.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonPolicePatrolMode : Script
{
    public CarbonPolicePatrolMode()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.P)
        {
            Ped player = Game.Player.Character;
            Model carM = new Model(VehicleHash.Police3);
            Model copM = new Model(PedHash.Cop01SMY);
            carM.Request(1200);
            copM.Request(1200);
            if (!carM.IsLoaded || !copM.IsLoaded)
            {
                Notification.Show("~r~[Carbon]~w~ Не удалось загрузить патруль.");
                return;
            }
            Vehicle cruiser = World.CreateVehicle(carM, player.Position + player.ForwardVector * 6f, player.Heading);
            if (cruiser != null && cruiser.Exists())
            {
                Function.Call(Hash.SET_VEHICLE_SIREN, cruiser.Handle, true);
                Ped partner = World.CreatePed(copM, player.Position - player.ForwardVector * 2f);
                if (partner != null && partner.Exists())
                {
                    partner.Weapons.Give(WeaponHash.CarbineRifle, 9999, true, true);
                    partner.Armor = 100;
                    player.PedGroup.Add(partner, false);
                    partner.SetIntoVehicle(cruiser, VehicleSeat.Passenger);
                }
                player.SetIntoVehicle(cruiser, VehicleSeat.Driver);
                Notification.Show("~b~[Carbon]~w~ Патрульный экипаж с напарником готов!");
            }
            carM.MarkAsNoLongerNeeded();
            copM.MarkAsNoLongerNeeded();
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "street_race_sprint": {
        "filename": "Carbon_StreetRaceSprint.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonStreetRaceSprint : Script
{
    private bool _racing;
    private Vector3 _finish;
    private Blip _blip;
    private int _startTime;
    private readonly Random _rng = new Random();

    public CarbonStreetRaceSprint()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.R)
        {
            if (_racing)
            {
                StopRace();
                Notification.Show("~b~[Carbon]~w~ Спринт отменён.");
                return;
            }
            Vector3 p = Game.Player.Character.Position;
            float angle = (float)(_rng.NextDouble() * Math.PI * 2.0);
            float dist = 900f + (float)(_rng.NextDouble() * 600f);
            float tx = p.X + (float)Math.Cos(angle) * dist;
            float ty = p.Y + (float)Math.Sin(angle) * dist;
            float tz = World.GetGroundHeight(new Vector2(tx, ty));
            if (tz < 1f) tz = p.Z;
            _finish = new Vector3(tx, ty, tz);
            _blip = World.CreateBlip(_finish);
            _blip.ShowRoute = true;
            _blip.Name = "Финиш спринта";
            _startTime = Game.GameTime;
            _racing = true;
            Notification.Show("~b~[RACE]~w~ Спринт начался! Доедь до финиша — награда $50,000!");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_racing) return;
        float d = Game.Player.Character.Position.DistanceTo(_finish);
        int secs = (Game.GameTime - _startTime) / 1000;
        GTA.UI.Screen.ShowSubtitle("~w~До финиша: ~b~" + (int)d + " м ~w~| Время: " + secs + " с", 150);
        if (d < 22f)
        {
            Game.Player.Money += 50000;
            StopRace();
            Notification.Show("~g~[RACE]~w~ ФИНИШ! Время: " + secs + " сек. Награда: +$50,000!");
        }
    }

    private void StopRace()
    {
        _racing = false;
        if (_blip != null && _blip.Exists()) _blip.Delete();
        _blip = null;
    }

    private void OnAborted(object sender, EventArgs e) { StopRace(); }
}
""",
    },
    "gang_wars": {
        "filename": "Carbon_GangWars.cs",
        "source": r"""using System;
using System.Collections.Generic;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonGangWars : Script
{
    private readonly List<Ped> _spawned = new List<Ped>();

    public CarbonGangWars()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.G)
        {
            Clear();
            SpawnWar();
        }
    }

    private void SpawnWar()
    {
        Ped player = Game.Player.Character;
        Model ballaM = new Model(PedHash.BallaOrig01GMY);
        Model famM = new Model(PedHash.Famfor01GMY);
        ballaM.Request(1200);
        famM.Request(1200);
        if (!ballaM.IsLoaded || !famM.IsLoaded) return;

        int g1 = Function.Call<int>(Hash.GET_HASH_KEY, "AMBIENT_GANG_BALLAS");
        int g2 = Function.Call<int>(Hash.GET_HASH_KEY, "AMBIENT_GANG_FAMILY");

        for (int i = 0; i < 6; i++)
        {
            Vector3 p1 = player.Position + player.ForwardVector * 20f + player.RightVector * ((i - 2.5f) * 2.5f);
            Vector3 p2 = player.Position + player.ForwardVector * 42f + player.RightVector * ((i - 2.5f) * 2.5f);
            Ped b = World.CreatePed(ballaM, p1);
            Ped f = World.CreatePed(famM, p2);
            if (b != null && b.Exists())
            {
                b.RelationshipGroup = g1;
                b.Weapons.Give(WeaponHash.SMG, 9999, true, true);
                _spawned.Add(b);
            }
            if (f != null && f.Exists())
            {
                f.RelationshipGroup = g2;
                f.Weapons.Give(WeaponHash.AssaultRifle, 9999, true, true);
                _spawned.Add(f);
            }
        }
        ballaM.MarkAsNoLongerNeeded();
        famM.MarkAsNoLongerNeeded();
        Notification.Show("~p~[GANG WAR]~w~ Началась перестрелка Ballas vs Families!");
    }

    private void Clear()
    {
        foreach (Ped p in _spawned)
            if (p != null && p.Exists()) p.Delete();
        _spawned.Clear();
    }

    private void OnAborted(object sender, EventArgs e) { Clear(); }
}
""",
    },
    "military_survival": {
        "filename": "Carbon_MilitarySurvival.cs",
        "source": r"""using System;
using System.Collections.Generic;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonMilitarySurvival : Script
{
    private bool _active;
    private int _wave;
    private int _lastSpawn;
    private readonly List<Ped> _enemies = new List<Ped>();
    private readonly Random _rng = new Random();

    public CarbonMilitarySurvival()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.M)
        {
            _active = !_active;
            if (!_active)
            {
                Cleanup();
                Notification.Show("~b~[SURVIVAL]~w~ Режим выживания остановлен.");
            }
            else
            {
                _wave = 0;
                _lastSpawn = 0;
                Notification.Show("~r~[SURVIVAL]~w~ ВОЛНЫ АРМИИ АКТИВИРОВАНЫ!");
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_active) return;
        _enemies.RemoveAll(p => p == null || !p.Exists() || !p.IsAlive);
        if (_enemies.Count == 0 && Game.GameTime - _lastSpawn > 3000)
        {
            _wave++;
            _lastSpawn = Game.GameTime;
            SpawnWave(Math.Min(10, 2 + _wave));
            Notification.Show("~r~[SURVIVAL]~w~ Волна #" + _wave + "!");
        }
    }

    private void SpawnWave(int count)
    {
        Model m = new Model(PedHash.Marine01SMY);
        m.Request(1200);
        if (!m.IsLoaded) return;
        Ped player = Game.Player.Character;
        for (int i = 0; i < count; i++)
        {
            float a = (float)(_rng.NextDouble() * Math.PI * 2.0);
            Vector3 pos = player.Position + new Vector3((float)Math.Cos(a) * 32f, (float)Math.Sin(a) * 32f, 0f);
            Ped enemy = World.CreatePed(m, pos);
            if (enemy != null && enemy.Exists())
            {
                enemy.Weapons.Give(WeaponHash.CarbineRifle, 9999, true, true);
                enemy.Armor = 60;
                enemy.Task.FightAgainst(player);
                _enemies.Add(enemy);
            }
        }
        m.MarkAsNoLongerNeeded();
    }

    private void Cleanup()
    {
        foreach (Ped p in _enemies)
            if (p != null && p.Exists()) p.Delete();
        _enemies.Clear();
    }

    private void OnAborted(object sender, EventArgs e) { Cleanup(); }
}
""",
    },
    "bounty_hunter": {
        "filename": "Carbon_BountyHunter.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonBountyHunter : Script
{
    private Ped _target;
    private Blip _blip;
    private readonly Random _rng = new Random();

    public CarbonBountyHunter()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.B)
        {
            ClearTarget();
            Model m = new Model(PedHash.Business01AMM);
            m.Request(1200);
            if (!m.IsLoaded) return;
            float a = (float)(_rng.NextDouble() * Math.PI * 2.0);
            Vector3 pos = Game.Player.Character.Position + new Vector3((float)Math.Cos(a) * 95f, (float)Math.Sin(a) * 95f, 0f);
            _target = World.CreatePed(m, pos);
            if (_target != null && _target.Exists())
            {
                _target.Armor = 100;
                _target.Weapons.Give(WeaponHash.Pistol, 999, true, true);
                _target.Task.FleeFrom(Game.Player.Character);
                _blip = _target.AddBlip();
                _blip.Name = "Цель: $100,000";
                Notification.Show("~y~[BOUNTY]~w~ Цель отмечена на радаре! Награда: $100,000!");
            }
            m.MarkAsNoLongerNeeded();
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (_target == null) return;
        if (!_target.Exists() || !_target.IsAlive)
        {
            Game.Player.Money += 100000;
            ClearTarget();
            Notification.Show("~g~[BOUNTY]~w~ Цель ликвидирована! +$100,000!");
        }
    }

    private void ClearTarget()
    {
        if (_blip != null && _blip.Exists()) _blip.Delete();
        _blip = null;
        _target = null;
    }

    private void OnAborted(object sender, EventArgs e) { ClearTarget(); }
}
""",
    },
    "air_support_chopper": {
        "filename": "Carbon_AirSupportChopper.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonAirSupportChopper : Script
{
    private Vehicle _heli;
    private Ped _pilot;

    public CarbonAirSupportChopper()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.H)
        {
            Cleanup();
            Model hm = new Model(VehicleHash.Buzzard);
            Model pm = new Model(PedHash.Pilot01SMM);
            hm.Request(1500);
            pm.Request(1500);
            if (!hm.IsLoaded || !pm.IsLoaded)
            {
                Notification.Show("~r~[Carbon]~w~ Не удалось вызвать вертолёт.");
                return;
            }
            Vector3 p = Game.Player.Character.Position + new Vector3(0f, 0f, 38f);
            _heli = World.CreateVehicle(hm, p, Game.Player.Character.Heading);
            if (_heli != null && _heli.Exists())
            {
                _pilot = World.CreatePed(pm, p);
                if (_pilot != null && _pilot.Exists())
                {
                    _pilot.SetIntoVehicle(_heli, VehicleSeat.Driver);
                    _heli.IsInvincible = true;
                    _pilot.IsInvincible = true;
                    Game.Player.Character.PedGroup.Add(_pilot, false);
                    Notification.Show("~b~[AIR SUPPORT]~w~ Боевой вертолёт Buzzard прикрывает вас с воздуха!");
                }
            }
            hm.MarkAsNoLongerNeeded();
            pm.MarkAsNoLongerNeeded();
        }
    }

    private void Cleanup()
    {
        if (_pilot != null && _pilot.Exists()) _pilot.Delete();
        if (_heli != null && _heli.Exists()) _heli.Delete();
        _pilot = null;
        _heli = null;
    }

    private void OnAborted(object sender, EventArgs e) { Cleanup(); }
}
""",
    },
    "personal_chauffeur": {
        "filename": "Carbon_PersonalChauffeur.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonPersonalChauffeur : Script
{
    private bool _auto;

    public CarbonPersonalChauffeur()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.A)
        {
            Ped ped = Game.Player.Character;
            if (!ped.IsInVehicle())
            {
                Notification.Show("~b~[Carbon]~w~ Сядьте в авто для автопилота!");
                return;
            }
            _auto = !_auto;
            if (!_auto)
            {
                ped.Task.ClearAll();
                GTA.UI.Screen.ShowSubtitle("~w~Автопилот: ~r~ВЫКЛ", 1200);
                return;
            }
            Blip wp = World.WaypointBlip;
            if (wp == null || !wp.Exists())
            {
                _auto = false;
                Notification.Show("~b~[Carbon]~w~ Сначала поставьте GPS-метку на карте!");
                return;
            }
            Function.Call(Hash.TASK_VEHICLE_DRIVE_TO_COORD_LONGRANGE,
                ped.Handle, ped.CurrentVehicle.Handle,
                wp.Position.X, wp.Position.Y, wp.Position.Z,
                32f, 786603, 12f);
            Notification.Show("~g~[AUTO]~w~ Автопилот везёт вас к метке!");
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (_auto && Game.Player.Character != null && Game.Player.Character.Exists())
            Game.Player.Character.Task.ClearAll();
    }
}
""",
    },
    "skydive_drop": {
        "filename": "Carbon_SkydiveDrop.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonSkydiveDrop : Script
{
    public CarbonSkydiveDrop()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.J)
        {
            Ped ped = Game.Player.Character;
            ped.Weapons.Give(WeaponHash.Parachute, 1, true, true);
            ped.Position = new Vector3(ped.Position.X, ped.Position.Y, ped.Position.Z + 1200f);
            Notification.Show("~b~[SKYDIVE]~w~ Прыжок с высоты 1200 м! Парашют выдан!");
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "tow_magnet_hook": {
        "filename": "Carbon_TowMagnetHook.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonTowMagnetHook : Script
{
    private Vehicle _towed;

    public CarbonTowMagnetHook()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.T)
        {
            if (_towed != null && _towed.Exists())
            {
                _towed.Detach();
                _towed = null;
                GTA.UI.Screen.ShowSubtitle("~w~Буксир отцеплен", 1100);
                return;
            }
            Ped ped = Game.Player.Character;
            if (!ped.IsInVehicle()) return;
            Vehicle myCar = ped.CurrentVehicle;
            Vehicle closest = null;
            float best = 14f;
            foreach (Vehicle v in World.GetNearbyVehicles(myCar.Position, 14f))
            {
                if (v == null || !v.Exists() || v == myCar) continue;
                float d = v.Position.DistanceTo(myCar.Position);
                if (d < best) { best = d; closest = v; }
            }
            if (closest != null)
            {
                closest.AttachTo(myCar, new Vector3(0f, -6.2f, 0.25f));
                _towed = closest;
                GTA.UI.Screen.ShowSubtitle("~g~Машина прицеплена на магнитный буксир!", 1500);
            }
            else
            {
                GTA.UI.Screen.ShowSubtitle("~w~Подъедьте ближе к другой машине", 1200);
            }
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (_towed != null && _towed.Exists()) _towed.Detach();
    }
}
""",
    },
    "full_arsenal_pro": {
        "filename": "Carbon_FullArsenalPro.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.UI;

public class CarbonFullArsenalPro : Script
{
    private readonly WeaponHash[] _weapons = new[]
    {
        WeaponHash.Minigun,
        WeaponHash.Railgun,
        WeaponHash.RPG,
        WeaponHash.HomingLauncher,
        WeaponHash.CombatMG,
        WeaponHash.CarbineRifleMk2,
        WeaponHash.HeavySniper,
        WeaponHash.RayPistol,
        WeaponHash.RayCarbine,
        WeaponHash.RayMinigun,
        WeaponHash.AssaultShotgun,
        WeaponHash.StickyBomb
    };

    public CarbonFullArsenalPro()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.W)
        {
            Ped ped = Game.Player.Character;
            foreach (WeaponHash w in _weapons)
            {
                ped.Weapons.Give(w, 9999, false, true);
            }
            ped.Armor = 100;
            Notification.Show("~g~[ARSENAL]~w~ Весь имба-арсенал + 9999 патронов выдан!");
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },

    # ─── 15 NEW OP SUPERPOWERS, WEAPONS & VEHICLES ───────────────────────────
    "spiderman_grapple": {
        "filename": "Carbon_SpidermanGrapple.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonSpidermanGrapple : Script
{
    private bool _pulling;
    private Vector3 _target;
    private int _startMs;

    public CarbonSpidermanGrapple()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.S)
        {
            Vector3 start = GameplayCamera.Position;
            Vector3 end = start + GameplayCamera.Direction * 180f;
            RaycastResult hit = World.Raycast(start, end, IntersectFlags.Everything, Game.Player.Character);
            if (hit.DidHit)
            {
                _target = hit.HitPosition + Vector3.WorldUp * 1.4f;
                _pulling = true;
                _startMs = Game.GameTime;
                GTA.UI.Screen.ShowSubtitle("~w~ПАУТИНА!", 800);
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_pulling) return;
        Ped ped = Game.Player.Character;
        ped.IsInvincible = true;
        Vector3 diff = _target - ped.Position;
        if (diff.Length() < 4.5f || Game.GameTime - _startMs > 2800)
        {
            _pulling = false;
            ped.IsInvincible = false;
            return;
        }
        diff.Normalize();
        ped.Velocity = diff * 54f;
    }

    private void OnAborted(object sender, EventArgs e)
    {
        _pulling = false;
        if (Game.Player.Character != null && Game.Player.Character.Exists())
            Game.Player.Character.IsInvincible = false;
    }
}
""",
    },
    "magneto_storm": {
        "filename": "Carbon_MagnetoStorm.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonMagnetoStorm : Script
{
    private bool _active;
    private float _angle;

    public CarbonMagnetoStorm()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.E)
        {
            _active = !_active;
            Notification.Show(_active ? "~b~[MAGNETO]~w~ Магнитный вихрь: ~g~ВКЛ~w~ (Q — запустить все авто вперёд!)" : "~b~[MAGNETO]~w~ Вихрь: ~r~ВЫКЛ");
        }
        else if (_active && e.KeyCode == Keys.Q)
        {
            Vector3 dir = GameplayCamera.Direction;
            foreach (Vehicle v in World.GetNearbyVehicles(Game.Player.Character.Position, 55f))
            {
                if (v != null && v.Exists() && v != Game.Player.Character.CurrentVehicle)
                    v.Velocity = dir * 90f;
            }
            _active = false;
            GTA.UI.Screen.ShowSubtitle("~b~МАГНИТНЫЙ ЗАЛП!", 1000);
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_active) return;
        _angle += 0.045f;
        Vector3 center = Game.Player.Character.Position + Vector3.WorldUp * 11f;
        int i = 0;
        foreach (Vehicle v in World.GetNearbyVehicles(Game.Player.Character.Position, 45f))
        {
            if (v == null || !v.Exists() || v == Game.Player.Character.CurrentVehicle) continue;
            float a = _angle + i * 0.85f;
            Vector3 goal = center + new Vector3((float)Math.Cos(a) * 16f, (float)Math.Sin(a) * 16f, (float)Math.Sin(a * 2f) * 3f);
            v.Velocity = (goal - v.Position) * 3.8f;
            i++;
        }
    }

    private void OnAborted(object sender, EventArgs e) { _active = false; }
}
""",
    },
    "time_stop_dio": {
        "filename": "Carbon_TimeStopDio.cs",
        "source": r"""using System;
using System.Collections.Generic;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonTimeStopDio : Script
{
    private bool _stopped;
    private readonly List<Entity> _frozen = new List<Entity>();

    public CarbonTimeStopDio()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.Z)
        {
            _stopped = !_stopped;
            if (!_stopped)
            {
                UnfreezeAll();
                Function.Call(Hash.CLEAR_TIMECYCLE_MODIFIER);
                GTA.UI.Screen.ShowSubtitle("~w~Время снова течёт!", 1200);
            }
            else
            {
                Function.Call(Hash.SET_TIMECYCLE_MODIFIER, "NG_filmic21");
                Function.Call(Hash.SET_TIMECYCLE_MODIFIER_STRENGTH, 0.55f);
                Notification.Show("~p~[ZA WARUDO]~w~ ВРЕМЯ ОСТАНОВЛЕНО!");
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_stopped) return;
        Ped player = Game.Player.Character;
        foreach (Vehicle v in World.GetNearbyVehicles(player.Position, 85f))
        {
            if (v != null && v.Exists() && v != player.CurrentVehicle && !v.IsPositionFrozen)
            {
                v.IsPositionFrozen = true;
                _frozen.Add(v);
            }
        }
        foreach (Ped p in World.GetNearbyPeds(player.Position, 85f))
        {
            if (p != null && p.Exists() && p != player && !p.IsPositionFrozen)
            {
                p.IsPositionFrozen = true;
                _frozen.Add(p);
            }
        }
    }

    private void UnfreezeAll()
    {
        foreach (Entity ent in _frozen)
            if (ent != null && ent.Exists()) ent.IsPositionFrozen = false;
        _frozen.Clear();
    }

    private void OnAborted(object sender, EventArgs e)
    {
        UnfreezeAll();
        Function.Call(Hash.CLEAR_TIMECYCLE_MODIFIER);
    }
}
""",
    },
    "tornado_vortex": {
        "filename": "Carbon_TornadoVortex.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonTornadoVortex : Script
{
    private bool _active;
    private Vector3 _pos;
    private float _spin;

    public CarbonTornadoVortex()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.V)
        {
            _active = !_active;
            if (_active)
            {
                _pos = Game.Player.Character.Position + Game.Player.Character.ForwardVector * 36f;
                Notification.Show("~b~[TORNADO]~w~ Торнадо сформировался впереди!");
            }
            else
            {
                Notification.Show("~b~[TORNADO]~w~ Торнадо рассеялся.");
            }
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_active) return;
        _spin += 0.08f;
        _pos += new Vector3((float)Math.Cos(_spin * 0.1f) * 0.22f, (float)Math.Sin(_spin * 0.1f) * 0.22f, 0f);
        Ped player = Game.Player.Character;

        foreach (Vehicle v in World.GetNearbyVehicles(_pos, 55f))
        {
            if (v == null || !v.Exists() || v == player.CurrentVehicle) continue;
            Vector3 toCenter = _pos - v.Position;
            toCenter.Z = 0f;
            Vector3 tangent = new Vector3(-toCenter.Y, toCenter.X, 0f);
            if (tangent.LengthSquared() > 0.01f) tangent.Normalize();
            v.ApplyForce(toCenter * 1.4f + tangent * 24f + Vector3.WorldUp * 26f);
        }
        foreach (Ped p in World.GetNearbyPeds(_pos, 40f))
        {
            if (p == null || !p.Exists() || p == player) continue;
            p.Ragdoll(400);
            p.ApplyForce(Vector3.WorldUp * 18f);
        }
    }

    private void OnAborted(object sender, EventArgs e) { _active = false; }
}
""",
    },
    "jedi_force_push": {
        "filename": "Carbon_JediForcePush.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonJediForcePush : Script
{
    public CarbonJediForcePush()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.F)
        {
            Vector3 origin = Game.Player.Character.Position;
            Vector3 dir = GameplayCamera.Direction;
            foreach (Vehicle v in World.GetNearbyVehicles(origin, 42f))
            {
                if (v == null || !v.Exists() || v == Game.Player.Character.CurrentVehicle) continue;
                Vector3 to = v.Position - origin;
                to.Normalize();
                if (Vector3.Dot(to, dir) > 0.25f)
                    v.Velocity = dir * 68f + Vector3.WorldUp * 22f;
            }
            foreach (Ped p in World.GetNearbyPeds(origin, 32f))
            {
                if (p == null || !p.Exists() || p == Game.Player.Character) continue;
                Vector3 to = p.Position - origin;
                to.Normalize();
                if (Vector3.Dot(to, dir) > 0.25f)
                {
                    p.Ragdoll(2000);
                    p.Velocity = dir * 48f + Vector3.WorldUp * 18f;
                }
            }
            GTA.UI.Screen.ShowSubtitle("~b~FORCE PUSH!", 900);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "laser_eyes": {
        "filename": "Carbon_LaserEyes.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonLaserEyes : Script
{
    private bool _enabled;
    private int _lastPulse;

    public CarbonLaserEyes()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.L)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled ? "~r~[HOMELANDER]~w~ Лазерные глаза: ~g~ВКЛ~w~ (Зажми E!)" : "~b~[Carbon]~w~ Лазерные глаза: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled || !Game.IsKeyPressed(Keys.E) || Game.GameTime - _lastPulse < 90) return;
        _lastPulse = Game.GameTime;
        Vector3 start = GameplayCamera.Position;
        Vector3 end = start + GameplayCamera.Direction * 150f;
        RaycastResult hit = World.Raycast(start, end, IntersectFlags.Everything, Game.Player.Character);
        Vector3 target = hit.DidHit ? hit.HitPosition : end;
        Function.Call(Hash.ADD_EXPLOSION, target.X, target.Y, target.Z, 2, 1.4f, true, false, 0.5f);
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "one_punch_man": {
        "filename": "Carbon_OnePunchMan.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.Native;
using GTA.UI;

public class CarbonOnePunchMan : Script
{
    private bool _enabled;

    public CarbonOnePunchMan()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.O)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled ? "~y~[ONE PUNCH]~w~ Удар Сайтамы: ~g~ВКЛ" : "~b~[Carbon]~w~ Удар Сайтамы: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        Function.Call(Hash.SET_PLAYER_MELEE_WEAPON_DAMAGE_MODIFIER, Game.Player.Handle, 50.0f);
        if (ped.IsInMeleeCombat)
        {
            Function.Call(Hash.SET_EXPLOSIVE_MELEE_THIS_FRAME, Game.Player.Handle);
            foreach (Vehicle v in World.GetNearbyVehicles(ped.Position + ped.ForwardVector * 3f, 4.5f))
            {
                if (v != null && v.Exists())
                    v.Velocity = ped.ForwardVector * 75f + Vector3.WorldUp * 25f;
            }
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        Function.Call(Hash.SET_PLAYER_MELEE_WEAPON_DAMAGE_MODIFIER, Game.Player.Handle, 1.0f);
    }
}
""",
    },
    "jetpack_thruster": {
        "filename": "Carbon_JetpackThruster.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonJetpackThruster : Script
{
    private bool _enabled;

    public CarbonJetpackThruster()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.K)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled ? "~b~[JETPACK]~w~ Реактивный ранец: ~g~ВКЛ~w~ (Space — взлёт!)" : "~b~[JETPACK]~w~ Ранец: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (ped.IsInVehicle()) return;
        if (Game.IsKeyPressed(Keys.Space))
        {
            ped.IsInvincible = true;
            Vector3 push = Vector3.WorldUp * 14f;
            if (Game.IsKeyPressed(Keys.W)) push += GameplayCamera.Direction * 18f;
            ped.Velocity = push;
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (Game.Player.Character != null && Game.Player.Character.Exists())
            Game.Player.Character.IsInvincible = false;
    }
}
""",
    },
    "submarine_car": {
        "filename": "Carbon_SubmarineCar.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonSubmarineCar : Script
{
    private bool _enabled;

    public CarbonSubmarineCar()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.U)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled ? "~b~[SUB]~w~ Подводное авто: ~g~ВКЛ" : "~b~[SUB]~w~ Подводное авто: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        ped.DrownsInWater = false;
        if (ped.IsInVehicle())
        {
            Vehicle v = ped.CurrentVehicle;
            v.IsInvincible = true;
            if (v.IsInWater)
            {
                Function.Call(Hash.SET_VEHICLE_ENGINE_ON, v.Handle, true, true, true);
                if (Game.IsKeyPressed(Keys.W))
                    Function.Call(Hash.SET_VEHICLE_FORWARD_SPEED, v.Handle, Math.Min(35f, v.Speed + 0.8f));
            }
        }
    }

    private void OnAborted(object sender, EventArgs e)
    {
        if (Game.Player.Character != null && Game.Player.Character.Exists())
            Game.Player.Character.DrownsInWater = true;
    }
}
""",
    },
    "sticky_wall_tires": {
        "filename": "Carbon_StickyWallTires.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonStickyWallTires : Script
{
    private bool _enabled;

    public CarbonStickyWallTires()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.C)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled ? "~b~[GRIP]~w~ Липкие шины (прижимная сила): ~g~ВКЛ" : "~b~[GRIP]~w~ Липкие шины: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (ped.IsInVehicle() && ped.CurrentVehicle.Driver == ped)
        {
            Vehicle v = ped.CurrentVehicle;
            v.ApplyForce(-v.UpVector * 1.45f);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "instant_max_tuning": {
        "filename": "Carbon_InstantMaxTuning.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonInstantMaxTuning : Script
{
    public CarbonInstantMaxTuning()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.N)
        {
            Ped ped = Game.Player.Character;
            if (!ped.IsInVehicle())
            {
                Notification.Show("~b~[Carbon]~w~ Сядьте в авто для фулл-тюнинга.");
                return;
            }
            Vehicle v = ped.CurrentVehicle;
            v.Mods.InstallModKit();
            v.Mods[VehicleModType.Engine].Index = v.Mods[VehicleModType.Engine].Count - 1;
            v.Mods[VehicleModType.Brakes].Index = v.Mods[VehicleModType.Brakes].Count - 1;
            v.Mods[VehicleModType.Transmission].Index = v.Mods[VehicleModType.Transmission].Count - 1;
            v.Mods[VehicleModType.Armor].Index = v.Mods[VehicleModType.Armor].Count - 1;
            v.Mods[VehicleModType.Suspension].Index = v.Mods[VehicleModType.Suspension].Count - 1;
            v.Mods[VehicleToggleModType.Turbo].IsInstalled = true;
            v.Mods[VehicleToggleModType.XenonHeadlights].IsInstalled = true;
            Function.Call(Hash.SET_VEHICLE_TYRES_CAN_BURST, v.Handle, false);
            v.Repair();
            Notification.Show("~g~[TUNING]~w~ МАКСИМАЛЬНЫЙ ТЮНИНГ (Турбо, Броня, Движок, Пулестойкие шины)!");
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "vehicle_paint_studio": {
        "filename": "Carbon_VehiclePaintStudio.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.UI;

public class CarbonVehiclePaintStudio : Script
{
    private int _idx;
    private readonly string[] _names = new[] { "Чёрный мат", "Хром", "Чистое золото", "Ледяной белый", "Карбоновый серый", "Алый металлик", "Полночный синий", "Изумруд" };
    private readonly VehicleColor[] _colors = new[]
    {
        VehicleColor.MatteBlack, VehicleColor.Chrome, VehicleColor.PureGold, VehicleColor.MetallicFrostWhite,
        VehicleColor.MetallicGraphiteBlack, VehicleColor.MetallicTorinoRed, VehicleColor.MetallicMidnightBlue, VehicleColor.MetallicRacingGreen
    };

    public CarbonVehiclePaintStudio()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.X)
        {
            Ped ped = Game.Player.Character;
            if (!ped.IsInVehicle()) return;
            _idx = (_idx + 1) % _colors.Length;
            ped.CurrentVehicle.Mods.PrimaryColor = _colors[_idx];
            ped.CurrentVehicle.Mods.SecondaryColor = _colors[_idx];
            GTA.UI.Screen.ShowSubtitle("~w~Покраска: ~b~" + _names[_idx], 1300);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "lowrider_hydraulics": {
        "filename": "Carbon_LowriderHydraulics.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonLowriderHydraulics : Script
{
    private bool _enabled;
    private int _lastHop;

    public CarbonLowriderHydraulics()
    {
        Tick += OnTick;
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.Y)
        {
            _enabled = !_enabled;
            Notification.Show(_enabled ? "~b~[HYDRAULICS]~w~ Гидравлика на любом авто: ~g~ВКЛ~w~ (Space — прыжок!)" : "~b~[HYDRAULICS]~w~ Гидравлика: ~r~ВЫКЛ");
        }
    }

    private void OnTick(object sender, EventArgs e)
    {
        if (!_enabled) return;
        Ped ped = Game.Player.Character;
        if (!ped.IsInVehicle() || ped.CurrentVehicle.Driver != ped) return;
        if (Game.IsKeyPressed(Keys.Space) && Game.GameTime - _lastHop > 450)
        {
            _lastHop = Game.GameTime;
            ped.CurrentVehicle.ApplyForce(new Vector3(0f, 0f, 9.5f));
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "emp_shockwave": {
        "filename": "Carbon_EMPShockwave.cs",
        "source": r"""using System;
using System.Windows.Forms;
using GTA;
using GTA.Native;
using GTA.UI;

public class CarbonEMPShockwave : Script
{
    public CarbonEMPShockwave()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.Q)
        {
            Ped ped = Game.Player.Character;
            int count = 0;
            foreach (Vehicle v in World.GetNearbyVehicles(ped.Position, 65f))
            {
                if (v == null || !v.Exists() || v == ped.CurrentVehicle) continue;
                Function.Call(Hash.SET_VEHICLE_ENGINE_ON, v.Handle, false, true, true);
                Function.Call(Hash.SET_VEHICLE_LIGHTS, v.Handle, 1);
                count++;
            }
            Notification.Show("~b~[EMP]~w~ Электромагнитный импульс! Отключено машин: " + count);
        }
    }

    private void OnAborted(object sender, EventArgs e) { }
}
""",
    },
    "clone_army": {
        "filename": "Carbon_CloneArmy.cs",
        "source": r"""using System;
using System.Collections.Generic;
using System.Windows.Forms;
using GTA;
using GTA.Math;
using GTA.UI;

public class CarbonCloneArmy : Script
{
    private readonly List<Ped> _clones = new List<Ped>();

    public CarbonCloneArmy()
    {
        KeyDown += OnKeyDown;
        Aborted += OnAborted;
    }

    private void OnKeyDown(object sender, KeyEventArgs e)
    {
        if (e.Shift && e.KeyCode == Keys.D)
        {
            if (_clones.Count > 0)
            {
                Clear();
                Notification.Show("~b~[CLONES]~w~ Армия клонов отозвана.");
                return;
            }
            Ped player = Game.Player.Character;
            Model model = player.Model;
            for (int i = 0; i < 6; i++)
            {
                float a = i * (float)(Math.PI * 2.0 / 6.0);
                Vector3 pos = player.Position + new Vector3((float)Math.Cos(a) * 3.2f, (float)Math.Sin(a) * 3.2f, 0f);
                Ped c = World.CreatePed(model, pos);
                if (c != null && c.Exists())
                {
                    c.IsInvincible = true;
                    c.Armor = 100;
                    c.Weapons.Give(WeaponHash.CarbineRifleMk2, 9999, true, true);
                    player.PedGroup.Add(c, false);
                    _clones.Add(c);
                }
            }
            Notification.Show("~g~[CLONES]~w~ Армия из 6 бессмертных клонов готова к бою!");
        }
    }

    private void Clear()
    {
        foreach (Ped p in _clones)
            if (p != null && p.Exists()) p.Delete();
        _clones.Clear();
    }

    private void OnAborted(object sender, EventArgs e) { Clear(); }
}
""",
    },
}
