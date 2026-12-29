-- Text coverage: log "TEXT <hex address>" for each string the game draws (skill's textcover.py). Needs --debugger.
-- 0x800B16B0(record) draws one line; the string pointer is at record + 16. The address is logged as the game reads it,
-- so a string shown through the viewer (warp.lua STR/PAGE) counts under its own ID.
local m = PCSX.getMemPtr()
local seen = {}
L.on_exec(0x800B16B0, function()
  local a = tonumber(PCSX.getRegisters().GPR.n.a0) % 0x200000 + 16
  local s = m[a] + m[a + 1] * 256 + m[a + 2] * 65536 + m[a + 3] * 16777216
  if not seen[s] then
    seen[s] = true
    L.log(string.format("TEXT %08X", s))
  elseif L.text then
    L.text(s)  -- humanqa.py play: a line shown again must still be named in the report
  end
end)
