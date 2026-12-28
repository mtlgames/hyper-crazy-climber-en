-- Debug warp: cold boot to any screen by name. Needs --debugger (exec hooks). RE notes: docs/re/debug.md.
--   python -X utf8 tools/skill.py emu.py build/hyper-crazy-climber_en.cue --out work/qa/warp --script tools/debug/warp.lua
--     --var "SCENE='stage3'" --debugger --frames 9000 --sheet
--   --var STR=n   string viewer: every string record of the scene's table shows string id n (0-46, see STRINGS)
--   --var CHAR=1  choose the bunny (1) or robot (2) on the way through player select
-- scene_states.py regen passes SCENE_FLAG/SCENE_VAL; the last SCENE_OK/SCENE_FAIL line in log.txt decides.

local mem = PCSX.getMemPtr()
local function ram(a) return a % 0x200000 end

local STATE, SUB, ROUND = 0x80108E80, 0x80108D7C, 0x80108F40
local function get(a) return mem[ram(a)] end
local function set(a, v) mem[ram(a)] = v end

-- via: title (title screen and menu), select (player select), map (stage map, climber chosen), stage (map choice)
-- settle: frames after the screen is entered before the run stops
local SCENES = {
  title        = { via = "title", sub = 1, settle = 700 },
  title_menu   = { via = "title", sub = 3, settle = 90 },
  load         = { via = "title", sub = 5, force = 5, settle = 240 },
  config       = { via = "title", sub = 6, force = 6, settle = 180 },
  config_type  = { via = "title", sub = 6, force = 6, settle = 300, press = { { 120, "up" }, { 170, "up" } } },
  config_sound = { via = "title", sub = 6, force = 6, settle = 300, press = { { 120, "up" } } },

  player_select = { via = "select", settle = 400 },
  player_bunny  = { via = "select", settle = 500, press = { { 400, "left" } } },
  player_robot  = { via = "select", settle = 500, press = { { 400, "right" } } },

  map        = { via = "map", settle = 240 },
  map_save   = { via = "map", settle = 500, press = { { 240, "select" } } },
  save_done  = { via = "map", settle = 960, press = { { 300, "select" }, { 500, "up" }, { 560, "up" }, { 620, "up" },
                 { 700, "circle" }, { 850, "up" }, { 920, "circle" } } },
  map_time   = { via = "map", state = 13, settle = 300 },
  slot       = { via = "map", state = 9, settle = 400 },
  game_over  = { via = "map", state = 5, settle = 450 },
  movies     = { via = "map", state = 12, settle = 400 },
  teaser     = { via = "map", fn = 0x80059658, settle = 100 }, -- unused "coming soon" screen: nothing calls it
  ending     = { via = "map", state = 8, ending = true, settle = 700 },
  credits    = { via = "map", state = 8, ending = true, settle = 3400 },

  stage_clear = { via = "stage", stage = 0, state = 6, settle = 240 },
}
-- short settle: with no spare lives a hazard ends a stage within a few seconds
for i = 1, 7 do SCENES["stage" .. i] = { via = "stage", stage = i - 1, settle = 110 } end

-- string tables: first record, record count, string id of the first record (20-byte records, pointer at +16)
local STRINGS = { config = { 0x80011104, 16 }, credits = { 0x80011E24, 14 }, card = { 0x800124BC, 18 } }
local TABLE_OF = { config = "config", config_type = "config", config_sound = "config",
                   credits = "credits", ending = "credits", map_save = "card", save_done = "card", load = "card" }

local function u32(a)
  a = ram(a)
  return mem[a] + mem[a + 1] * 256 + mem[a + 2] * 65536 + mem[a + 3] * 16777216
end
local function set32(a, v)
  for i = 0, 3 do set(a + i, math.floor(v / 256 ^ i) % 256) end
end

-- On an unmodified build only, test the proposed font area (unreferenced RGB conversion).
if TRAP_FONT then
  local armed = false
  L.on_exec(0x800B5874, function()
    if not armed then
      armed = true
      for a = 0x800B1820, 0x800B1B9C, 4 do set32(a, 13) end -- BREAK
      L.log("TRAP_FONT armed")
    end
  end)
end
-- string id -> address: the 47 distinct pointers, in table order
local function string_addr(id)
  local seen, list = {}, {}
  for _, key in ipairs({ "config", "credits", "card" }) do
    local base, n = STRINGS[key][1], STRINGS[key][2]
    for i = 0, n - 1 do
      local p = u32(base + i * 20 + 16)
      if not seen[p] then seen[p] = true; list[#list + 1] = p end
    end
  end
  return list[id + 1] or error("warp.lua: no string " .. id)
end

local S = SCENE ~= nil and SCENE ~= "" and SCENES[SCENE] or nil
if SCENE ~= nil and SCENE ~= "" and not S then error("warp.lua: no scene " .. tostring(SCENE)) end

local frame, entered, last, patched = 0, nil, nil, false
local function enter(why)
  if not entered then entered = frame; L.log("WARP " .. SCENE .. " " .. why .. " frame " .. frame) end
end

local function patch_strings()
  if not patched and PAGE then
    -- Batch viewer. Keep the four sound-test rows or the three card prompt rows
    -- and change only their sources. PAGE uses the same numbering as STR.
    patched = true
    local config = SCENE == "config_sound"
    local addr = config and 0x80011104 + 11 * 20 or 0x800124BC + 20
    local n = config and 4 or 3
    local sources = {}
    for i = 1, n do sources[i] = string_addr(PAGE + i - 1) end
    for i, src in ipairs(sources) do
      set32(addr + (i - 1) * 20 + 16, src)
      if GLYPHS then
        for j = 0, 31 do
          local k = (i - 1) * 24 + j
          set(src + j, j < 24 and math.max(32, k + 31) or 32)
        end
      end
    end
    L.log("PAGE " .. PAGE)
    return
  end
  if patched or not STR then return end
  patched = true
  local t = STRINGS[TABLE_OF[SCENE] or error("warp.lua: scene " .. SCENE .. " has no string table")]
  local addr = string_addr(STR)
  for i = 0, t[2] - 1 do set32(t[1] + i * 20 + 16, addr) end
  L.log(string.format("STRING %d at %08x", STR, addr))
end

local selecting = false
if S then
  if PAGE and SCENE == "save_done" then
    L.on_exec(0x800B361C, function()
      local gpr = PCSX.getRegisters().GPR.n
      gpr.a0, gpr.a1 = 0x800124BC + 20, 3
    end)
  end
  -- main state dispatcher, after `lbu v0, state`: override v0 and the state byte together
  local function go(s)
    set(STATE, s)
    PCSX.getRegisters().GPR.n.v0 = s
  end
  local intro_done, map_done = false, false
  L.on_exec(0x8001361C, function()
    local s = get(STATE)
    patch_strings()
    if S.via == "title" then return end
    if not intro_done and s == 7 then
      intro_done = true; selecting = true
      go(1)
      if S.via == "select" then enter("select") end
    elseif not map_done and s == 11 then
      map_done = true; selecting = false
      if S.ending then
        set(ROUND, 6); set(0x80109094, 6); set(0x80108DC0, 0); go(8); enter("ending")
      elseif S.via == "map" then
        if S.state then go(S.state) end
        enter("map")
      end
    elseif S.via == "stage" and s == 3 and not entered then
      if S.state then go(S.state) end
      enter("stage")
    end
  end)
  -- dispatcher, after the jump table load: replace the handler with an arbitrary function
  L.on_exec(0x80013640, function()
    if S.fn and entered and not S.called then
      S.called = true
      set(SUB, 0)
      PCSX.getRegisters().GPR.n.v0 = S.fn
    end
  end)
  -- map confirm, after `lbu v0, chosen round`
  L.on_exec(0x800632C4, function()
    if S.stage then PCSX.getRegisters().GPR.n.v0 = S.stage end
  end)
  -- title dispatcher, after `lbu v0, substate`: replace the menu loop with the load or config screen
  L.on_exec(0x80055990, function()
    if S.force and frame > 0 and get(SUB) == 3 then
      set(SUB, S.force)
      PCSX.getRegisters().GPR.n.v0 = S.force
    end
  end)
end

local pressed, selected_at = 0, nil
L.on_frame(function()
  frame = frame + 1
  if not S then return end
  if S.via == "title" then
    local state, sub = get(STATE), get(SUB)
    if state == 7 then patch_strings() end -- not before: the EXE's tables aren't loaded in the first frames
    if state == 7 and sub == 1 and S.sub ~= 1 and frame - pressed >= 90 then pressed = frame; L.press("start", 6) end
    if state == 7 and sub == S.sub then enter("title") end
  elseif selecting and S.via ~= "select" then
    -- CHAR: move the cursor once player select is up (400 frames in), confirm only after that
    selected_at = selected_at or frame
    local t = frame - selected_at
    if CHAR and t == 400 then L.press(CHAR == 1 and "left" or "right", 6) end
    if frame % 60 == 0 and (not CHAR or t > 500) then L.press("circle", 6) end
  elseif S.via == "stage" and not entered and get(STATE) == 11 then
    if frame % 90 == 0 then L.press("circle", 6) end
  end
  if entered then
    for _, p in ipairs(S.press or {}) do
      if frame == entered + p[1] then L.press(p[2], 6) end
    end
    if SCENE_FLAG then
      -- a stage scene must also be on the stage it asked for
      local ok = get(SCENE_FLAG) == SCENE_VAL and (S.via ~= "stage" or get(ROUND) == S.stage)
      if ok ~= last then
        L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. frame)
        last = ok
      end
    end
    if frame == entered + (SETTLE or S.settle) then L.stop() end
  end
end)
