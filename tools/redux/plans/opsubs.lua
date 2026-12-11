-- Boot without presses (the opening movie plays in full), screenshots every second 38..80 s and 170..185 s,
-- then START (title screen) and a screenshot of the title.
local p = {}
for s = 38, 80 do p[#p + 1] = { frame = s * 60, shot = string.format("o%03d", s) } end
for s = 170, 186 do p[#p + 1] = { frame = s * 60, shot = string.format("o%03d", s) } end
p[#p + 1] = { frame = 190 * 60, press = "START" }
p[#p + 1] = { frame = 196 * 60, shot = "title" }
p[#p + 1] = { frame = 197 * 60, quit = true }
return p
