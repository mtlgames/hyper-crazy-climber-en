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
  config_type1 = { via = "title", sub = 6, force = 6, settle = 340, press = { { 120, "up" }, { 170, "up" }, { 230, "left" } } },
  config_type2 = { via = "title", sub = 6, force = 6, settle = 400,
                   press = { { 120, "up" }, { 170, "up" }, { 230, "left" }, { 290, "right" } } },
  config_type3 = { via = "title", sub = 6, force = 6, settle = 340, press = { { 120, "up" }, { 170, "up" }, { 230, "right" } } },
  -- pick slot 1 and YES; needs a card (--sav) with a save, such as the one the save_done run leaves
  load_done    = { via = "title", sub = 3, settle = 1500, press = { { 90, "down" }, { 150, "circle" }, { 500, "up" }, { 560, "up" },
                   { 620, "up" }, { 700, "circle" }, { 850, "up" }, { 920, "circle" } } },

  player_select = { via = "select", settle = 400 },
  player_bunny  = { via = "select", settle = 500, press = { { 400, "left" } } },
  player_robot  = { via = "select", settle = 500, press = { { 400, "right" } } },
  player_climber = { via = "select", settle = 600, press = { { 400, "left" }, { 500, "right" } } },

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
  -- a play that misses: coins (0x80108F88), close the help, insert a coin, stop the reels; ends on the MISS plate
  slot_miss   = { via = "map", state = 9, settle = 995, poke = { [0x80108F88] = 9 },
                  press = { { 420, "circle" }, { 540, "triangle" }, { 600, "circle" }, { 660, "circle" }, { 720, "circle" },
                            { 780, "circle" } } },
}
-- The stage map with n stages cleared (0x80109094; the slot machine opens at 2, stage 7 at 6) and their bonus round
-- crystals won (flags from 0x80108CDC).
local function cleared(n)
  local poke = { [0x80109094] = n }
  for i = 0, n - 1 do poke[0x80108CDC + i] = 1 end
  return { via = "map", settle = 300, poke = poke }
end
SCENES.map_half = cleared(3)
SCENES.map_open = cleared(6)
-- Signs partway up a stage: `at` moves the background (scroll y of the stage's GsBG, 3072 at the start) there.
SCENES.sign_rocks = { via = "stage", stage = 0, settle = 110, at = { { 60, 0x8017601A, 1840, 2 } } }
SCENES.sign_ahead = { via = "stage", stage = 5, settle = 110, at = { { 60, 0x8017601A, 1530, 2 } } }
-- Bonus round, entered as 0x800273D4 does: 60 seconds (0x80108C48), frame counter 0. Catching 100 crystals (0x80108E38)
-- ends it with a prize: the 10000 PTS tag when the other prize has been won before (0x80108C18), else that prize.
-- With `seconds` it runs out of time instead.
local function bonus(seconds, crystals, won, settle)
  return { via = "stage", stage = 0, state = 10, settle = settle, poke = { [0x80108C48] = seconds, [0x80108B30] = 0 },
           at = crystals and { { 500, 0x80108C18, won, 1 }, { 500, 0x80108E38, crystals, 1 } } or nil }
end
SCENES.bonus = bonus(60, nil, nil, 800)
SCENES.bonus_points = bonus(60, 100, 1, 1500)
SCENES.bonus_prize = bonus(60, 100, 0, 1500)
SCENES.bonus_lost = bonus(6, nil, nil, 1500)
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

-- Staff names. The English build packs them into any texture row, so a slot's 32 bytes are not its two names:
-- read each name through its sprite descriptor. { sprite, retail cells } per slot, as STAFF in tools/lettering.py.
local STAFF_BASE, SPRITES, ROLL_X, ROLL_IDS = 0x80011C2C, 0x800EEF64, 0x80011F3E, 0x80012020
local STAFF = {
  { { 1, 16 }, { 2, 16 } }, { { 3, 16 }, { 4, 16 } }, { { 7, 18 }, { 8, 14 } }, { { 10, 32 } },
  { { 12, 16 }, { 13, 16 } }, { { 16, 32 } }, { { 18, 16 }, { 9, 16 } }, { { 20, 16 }, { 19, 16 } },
  { { 22, 18 }, { 23, 14 } }, { { 5, 16 }, { 6, 16 } }, { { 24, 16 }, { 11, 16 } }, { { 15, 16 }, { 17, 16 } },
  { { 21, 32 } }, { { 14, 32 } },
}
local function u16(a) return get(a) + get(a + 1) * 256 end
local function set16(a, v) set(a, v % 256); set(a + 1, math.floor(v / 256)) end

-- False for the retail and marker layouts, where each name sits in its own slot's row.
local function packed()
  for slot, fields in ipairs(STAFF) do
    local x = 0
    for _, f in ipairs(fields) do
      local a = SPRITES + 28 * (f[1] - 1)
      if u16(a + 10) == 511 then return false end -- the retail descriptors
      if get(a + 7) ~= (slot - 1) * 16 or get(a + 6) ~= x or u16(a) ~= f[2] * 8 then return true end
      x = x + f[2] * 8
    end
  end
  return false
end

local names -- read once, before any row is reused as a buffer
local function read_names()
  if names then return end
  names = {}
  for slot, fields in ipairs(STAFF) do
    names[slot] = {}
    for i, f in ipairs(fields) do
      local a = SPRITES + 28 * (f[1] - 1)
      local row, chars = STAFF_BASE + get(a + 7) / 16 * 36 + get(a + 6) / 8, {}
      for j = 0, u16(a) / 8 - 1 do chars[#chars + 1] = string.char(get(row + j)) end
      names[slot][i] = table.concat(chars)
    end
  end
end

local buffers = 0 -- the staff rows, reused to hold what the box shows
local function buffer(text)
  local a = STAFF_BASE + buffers * 36
  buffers = buffers + 1
  for i = 0, 31 do set(a + i, i < #text and text:byte(i + 1) or 32) end
  return a
end

-- The addresses that show the string at addr in a box of `cells` characters. A staff pair too long for one box
-- gets one address per name (--var FIELD=1|2 picks one).
local function box(addr, cells)
  local slot = (addr - STAFF_BASE) / 36 + 1
  if not STAFF[slot] or not packed() then return { addr } end
  read_names()
  local parts = names[slot]
  if FIELD then return { buffer(parts[FIELD] or parts[1]) } end
  local joined = table.concat(parts, "  ")
  if #joined > cells then joined = table.concat(parts, " ") end
  if #joined <= cells then return { buffer(joined) } end
  local out = {}
  for i, part in ipairs(parts) do out[i] = buffer(part) end
  return out
end

-- The credit roll samples its rows through the sprites: make every name sprite show one of the box's rows.
local function roll_shows(addrs)
  local widths = {}
  for sprite = 1, 24 do
    local a, row = SPRITES + 28 * (sprite - 1), (sprite - 1) % #addrs
    local len = 32
    while len > 1 and get(addrs[row + 1] + len - 1) == 32 do len = len - 1 end
    widths[sprite] = len * 8
    set16(a, len * 8); set(a + 6, 0); set(a + 7, row * 16)
  end
  for i = 0, 55 do
    local w = widths[get(ROLL_IDS + i)]
    if w then set16(ROLL_X + 4 * i, math.floor((320 - w) / 2)) end
  end
end

-- STAFF_DUMP=1 (tests/test_viewer.py): log what the viewer shows for each of the 14 staff strings, then stop.
local function dump_staff()
  for slot = 1, #STAFF do
    buffers = 0
    local out = {}
    for _, a in ipairs(box(STAFF_BASE + (slot - 1) * 36, 32)) do
      local hex = {}
      for i = 0, 31 do hex[#hex + 1] = string.format("%02x", get(a + i)) end
      out[#out + 1] = string.format("%08x:%s", a, table.concat(hex))
    end
    L.log("STAFF " .. slot .. " " .. table.concat(out, " "))
  end
end

-- ROLL_DUMP=1 (tests/test_viewer.py): once the game has uploaded the 14 credit rows, log every staff sprite, the
-- bytes it samples (row v/16 is the string of credit record v/16) and the roll's x positions, then stop.
local function dump_roll()
  for sprite = 1, 24 do
    local a = SPRITES + 28 * (sprite - 1)
    local w, u, v = u16(a), get(a + 6), get(a + 7)
    local text = u32(STRINGS.credits[1] + math.floor(v / 16) * 20 + 16) + math.floor(u / 8)
    local hex = {}
    for i = 0, math.floor(w / 8) - 1 do hex[#hex + 1] = string.format("%02x", get(text + i)) end
    L.log(string.format("SPRITE %d %d %d %d %d %d %d %d %s", sprite, w, u16(a + 2), u16(a + 4), u, v,
                        u16(a + 8), u16(a + 10), table.concat(hex)))
  end
  for i = 0, 55 do L.log(string.format("ROLL %d %d %d", i, get(ROLL_IDS + i), u16(ROLL_X + 4 * i))) end
end

local S = SCENE ~= nil and SCENE ~= "" and SCENES[SCENE] or nil
if SCENE ~= nil and SCENE ~= "" and not S then error("warp.lua: no scene " .. tostring(SCENE)) end
if STAGE and S and S.stage then S.stage = STAGE - 1 end -- --var STAGE=1..7: the same scene on another stage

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
    for i = 1, n do sources[i] = box(string_addr(PAGE + i - 1), config and 26 or 32)[1] end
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
  local addrs = box(addr, t == STRINGS.config and 26 or 32)
  for i = 0, t[2] - 1 do set32(t[1] + i * 20 + 16, addrs[i % #addrs + 1]) end
  -- The packed sprites sample other parts of the rows, so point them at this box whatever its address
  -- (string 16 lives where the first buffer does).
  if t == STRINGS.credits and packed() then roll_shows(addrs) end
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
        for a, v in pairs(S.poke or {}) do set(a, v) end
        if S.state then go(S.state) end
        enter("map")
      end
    elseif S.via == "stage" and s == 3 and not entered then
      for a, v in pairs(S.poke or {}) do set(a, v) end
      if S.state then go(S.state) end
      enter("stage")
    end
  end)
  if ROLL_DUMP then
    local dumped = false
    L.on_exec(0x800B03AC, function()
      if not dumped then dumped = true; dump_roll(); L.stop() end
    end)
  end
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
    if state == 7 and STAFF_DUMP and not patched then patched = true; dump_staff(); L.stop() end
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
    if MAX and frame == entered + 40 then -- --var MAX=1: the largest score (the game's cap) and 99 coins
      set32(0x80108B38, 9999999); set(0x80108F88, 99)
    end
    for _, p in ipairs(S.press or {}) do
      if frame == entered + p[1] then L.press(p[2], 6) end
    end
    for _, p in ipairs(S.at or {}) do -- { frame, address, value, bytes }
      if frame == entered + p[1] then
        for i = 0, p[4] - 1 do set(p[2] + i, math.floor(p[3] / 256 ^ i) % 256) end
      end
    end
    if SCENE_FLAG then
      -- a stage scene must also be on the stage it asked for
      local ok = get(SCENE_FLAG) == SCENE_VAL and (S.via ~= "stage" or get(ROUND) == S.stage)
      if ok ~= last then
        L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. frame)
        last = ok
      end
    end
    for _, t in ipairs(SNAP or {}) do -- --var "SNAP={60,120}": shots t0060.png.. that many frames after the screen is entered
      if frame == entered + t then L.shot(string.format("t%04d", t)) end
    end
    if frame == entered + (SETTLE or S.settle) then L.stop() end
  end
end)
