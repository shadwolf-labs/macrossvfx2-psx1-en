-- Boot without presses: the opening movie plays in full. RAM/VRAM dumps and screenshots during it.
local p = {}
for s = 30, 200, 5 do p[#p + 1] = { frame = s * 60, shot = string.format("o%03d", s) } end
for _, s in ipairs({ 55, 80, 120, 170 }) do p[#p + 1] = { frame = s * 60 + 3, dump = string.format("o%03d", s) } end
p[#p + 1] = { frame = 80 * 60 + 5, peek = 0x800A86FC, len = 32 }
p[#p + 1] = { frame = 80 * 60 + 6, peek = 0x800B9E78, len = 16 }
p[#p + 1] = { frame = 80 * 60 + 7, peek = 0x80084288, len = 4 }
p[#p + 1] = { frame = 200 * 60, quit = true }
return p
