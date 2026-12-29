-- Mjod -> DaVinci Resolve. Run from: Workspace > Scripts > Mjod_Import
-- Builds one Resolve project for every ad folder listed in C:\Mjod\list.txt that has no project yet.
-- Ad folder: clean.mp4 (V1), captioned.mp4 (V2), voice.wav (A1), sfx.wav (A2), captions.srt (subtitles, optional)
local ROOT = "C:\\Mjod\\"
local resolve = resolve or Resolve()
local pm = resolve:GetProjectManager()

local function exists(p) local f = io.open(p, "rb"); if f then f:close(); return true end; return false end
local function import(mp, p)
  if not exists(p) then print("missing: " .. p); return nil end
  local r = mp:ImportMedia({ p })
  if r and r[1] then return r[1] end
  print("could not import: " .. p); return nil
end

local function build(name)
  local dir = ROOT .. name .. "\\"
  if not exists(dir .. "clean.mp4") then return false end
  local proj = pm:CreateProject(name)          -- nil when a project with this name exists: never touched
  if not proj then print("already there, skipped: " .. name); return false end
  proj:SetSetting("timelineFrameRate", "30")
  proj:SetSetting("timelineResolutionWidth", "1080")
  proj:SetSetting("timelineResolutionHeight", "1920")
  local mp = proj:GetMediaPool()
  local clean, cap = import(mp, dir .. "clean.mp4"), import(mp, dir .. "captioned.mp4")
  local voice, sfx = import(mp, dir .. "voice.wav"), import(mp, dir .. "sfx.wav")
  if not clean then return false end
  local tl = mp:CreateEmptyTimeline(name)
  if not tl then print("could not create the timeline"); return false end
  proj:SetCurrentTimeline(tl)
  while tl:GetTrackCount("video") < 2 do if not tl:AddTrack("video") then break end end
  while tl:GetTrackCount("audio") < 2 do if not tl:AddTrack("audio", "stereo") then break end end
  local start = tl:GetStartFrame()
  local last = (tonumber(clean:GetClipProperty("Frames")) or 1) - 1
  local function put(item, kind, track, label)
    if not item then return end
    local r = mp:AppendToTimeline({ { mediaPoolItem = item, startFrame = 0, endFrame = last,
                                      mediaType = kind, trackIndex = track, recordFrame = start } })
    if not (r and r[1]) then print("not placed (drag it by hand from the media pool): " .. label) end
    tl:SetTrackName(kind == 1 and "video" or "audio", track, label)
  end
  put(clean, 1, 1, "Clean"); put(cap, 1, 2, "Captioned"); put(voice, 2, 1, "Voice"); put(sfx, 2, 2, "SFX")
  if exists(dir .. "captions.srt") then import(mp, dir .. "captions.srt") end
  pm:SaveProject(); resolve:OpenPage("edit")
  print("done: " .. name); return true
end

local f = io.open(ROOT .. "list.txt", "r")
if not f then print("C:\\Mjod\\list.txt not found: run install.bat first"); return end
local n = 0
for line in f:lines() do
  local name = line:gsub("[\r\n]", ""):gsub("%s+$", "")
  if name ~= "" and build(name) then n = n + 1 end
end
f:close()
print("new projects: " .. n)
