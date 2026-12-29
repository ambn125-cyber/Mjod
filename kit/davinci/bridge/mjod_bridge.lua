-- Mjod bridge v3. Started by the user from Workspace > Scripts inside DaVinci Resolve (free edition).
-- Polls DIR/mjod.lua; when that file returns a table with a new id, runs its fn(ctx) once.
-- Answers through Resolve's own log: a scratch timeline called TEST_* is renamed and exported.
-- No network, no process launching, deletes nothing. Ends when a newer click takes over, on
-- ctx.stop = true, or when Resolve's API stops answering; it always logs why it ended.
local DIR = "C:/Users/HaMaDa/.davinci-resolve-lua-mcp"
local REQ = DIR .. "/mjod.lua"

local r = resolve
if not r and Resolve then local ok, v = pcall(Resolve); if ok then r = v end end
local F = fusion or fu or app
if not F and r then local ok, v = pcall(function() return r:Fusion() end); if ok then F = v end end

local function scratch()
  local p = r:GetProjectManager():GetCurrentProject()
  for i = 1, p:GetTimelineCount() do
    local tl = p:GetTimelineByIndex(i)
    if tl and tl:GetName():sub(1, 5) == "TEST_" then return tl end
  end
  return p:GetMediaPool():CreateEmptyTimeline("TEST_mjod")
end

-- tag + text, 90 characters per log line
local seq = 0
local function report(tag, text)
  seq = seq + 1
  text = tostring(text):gsub('[\r\n"]', " ")
  return pcall(function()
    local tl = scratch()
    local part = 0
    for i = 1, math.max(#text, 1), 90 do
      part = part + 1
      tl:SetName("TEST_" .. tag .. "_" .. seq .. "." .. part .. "[" .. text:sub(i, i + 89) .. "]")
      tl:Export(DIR .. "/log.edl", r.EXPORT_EDL, r.EXPORT_NONE)
    end
    tl:SetName("TEST_mjod")
  end)
end

local function probe()
  local out = {}
  local function try(n, f)
    local ok, v = pcall(f)
    out[#out + 1] = n .. "=" .. (ok and "" or "ERR:") .. tostring(v)
  end
  local tl = scratch()
  try("ver", function() return r:GetVersionString() end)
  try("wait", function() return type(bmd.wait) end)
  try("fileexists", function() return bmd.fileexists(DIR) end)
  try("loadfile", function() return type(loadfile) end)
  try("map", function() return F:MapPath("Profile:") end)
  try("setp", function() return F:SetPrefs("Global.MjodBridge.T", "hello") end)
  try("getp", function() return F:GetPrefs("Global.MjodBridge.T") end)
  try("save", function() return F:SavePrefs() end)
  try("io", function() return type(io) end)
  try("fcpxml", function() return tl:Export(DIR .. "/p.fcpxml", r.EXPORT_FCPXML_1_10, r.EXPORT_NONE) end)
  try("drt", function() return tl:Export(DIR .. "/p.drt", r.EXPORT_DRT, r.EXPORT_NONE) end)
  try("otio", function() return tl:Export(DIR .. "/p.otio", r.EXPORT_OTIO, r.EXPORT_NONE) end)
  try("csv", function() return tl:Export(DIR .. "/p.csv", r.EXPORT_TEXT_CSV, r.EXPORT_NONE) end)
  return table.concat(out, " | ")
end

local token = tostring(os.time()) .. "_" .. tostring(math.random(1000, 9999))
local function get_token() return F:GetPrefs("Global.MjodBridge.Token") end
pcall(function() F:SetPrefs("Global.MjodBridge.Token", token) end)
local okt, seen = pcall(get_token)
local takeover = okt and seen == token        -- only trust the token where prefs read back

local ctx = { resolve = r, fusion = F, dir = DIR, token = token, stop = false, report = report }

local last
local function read_request()
  local okl, chunk, lerr = pcall(loadfile, REQ)
  if not okl or not chunk then return nil, "loadfile " .. tostring(okl and lerr or chunk) end
  local okq, q = pcall(chunk)
  if not okq or type(q) ~= "table" then return nil, "chunk " .. tostring(q) end
  return q
end

local function loop()
  if type(bmd) ~= "table" and type(bmd) ~= "userdata" then return "no bmd" end
  local q0 = bmd.fileexists(REQ) and read_request()
  if q0 then last = q0.id end                 -- never run a request that was already there
  local n, strikes, last_err = 0, 0, nil
  while true do
    bmd.wait(0.1)
    n = n + 1
    if n == 20 then report("alive", "ticks=20 takeover=" .. tostring(takeover)) end
    if ctx.stop then return "asked to stop" end
    if takeover then
      local ok, v = pcall(get_token)
      if ok and v ~= nil and v ~= token then return "newer click" end
    end
    if n % 50 == 0 then
      local ok, v = pcall(function() return r:GetVersionString() end)
      strikes = (ok and v) and 0 or strikes + 1
      if strikes >= 3 then return "api gone" end
    end
    if bmd.fileexists(REQ) then
      local q, err = read_request()
      if not q then
        if err ~= last_err then last_err = err; report("badreq", err) end
      elseif q.id and q.id ~= last and type(q.fn) == "function" then
        last = q.id
        local ok, v = pcall(q.fn, ctx)
        report(ok and "ok" or "err", tostring(q.id) .. " " .. tostring(v))
      end
    end
  end
end

local okp, info = pcall(probe)
report("probe", tostring(info) .. " | token=" .. tostring(seen) .. " takeover=" .. tostring(takeover))
local ok, why = pcall(loop)
report("end", tostring(ok) .. " " .. tostring(why))
