-- Original disc only. Add as a second script on the credits warp to test CLUT selection.
local mem = PCSX.getMemPtr()
L.on_exec(0x800B0318, function()
  local y = CLUT or 485
  for i = 0, 23 do
    local addr = 0xEEF64 + i * 28 + 10
    mem[addr], mem[addr + 1] = y % 256, math.floor(y / 256)
  end
  L.log("Staff CLUT " .. y)
end)
