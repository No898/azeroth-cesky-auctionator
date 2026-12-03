-- Panely výroby a očarování se řídí vlajkou nativního okna profese.
-- Bez hlavního addonu nebo jeho API zůstávají česky.
local _, addon = ...
local translation = AUCTIONATOR_LOCALES_OVERRIDE
local KEYS = {"TO_CRAFT_COLON", "PROFIT_COLON", "CHEAPEST_QUALITY_COST_COLON", "PROFIT_WARNING_NOT_EXACT_ITEM",
  "PROFIT_WARNING_MISSING", "PROFIT_WARNING_AGE"}
local PANELS = {
  {name = "AuctionatorCraftingInfo", owner = "CraftingInfo"},
  {name = "AuctionatorEnchantInfoFrame", owner = "EnchantInfo"},
}
local api, english, subscribed
local hooked = {}
local englishPanels = setmetatable({}, {__mode = "k"})
local pending = setmetatable({}, {__mode = "k"})

local function Ours()
  return AUCTIONATOR_LOCALES_OVERRIDE == translation
end

local function Core()
  if api then return api end
  local portal = type(AzerothCeskyAPI) == "table" and AzerothCeskyAPI
  if not portal or type(portal.GetInterface) ~= "function" then return end
  local ok, value = pcall(portal.GetInterface, 1)
  if ok and type(value) == "table" and type(value.IsWindowOriginal) == "function" then
    api = value
    return api
  end
end

local function Original(frame)
  local core = Core()
  if not core then return false end
  local ok, value = pcall(core.IsWindowOriginal, frame)
  return ok and value == true
end

local function English()
  if english then return english end
  local factory = type(AUCTIONATOR_LOCALES) == "table" and AUCTIONATOR_LOCALES.enUS
  if type(factory) ~= "function" then return end
  local ok, values = pcall(factory)
  if not ok or type(values) ~= "table" then return end
  english = {}
  for _, key in ipairs(KEYS) do
    if type(values[key]) == "string" then english[key] = values[key]:gsub("\\n", "\n") end
  end
  english.SEARCH = type(values.SEARCH) == "string" and values.SEARCH or nil
  return english
end

-- Pro jedno synchronní sestavení textu použij enUS a hned vrať české hodnoty.
local function InfoText(owner)
  local strings = English()
  local module = Auctionator and Auctionator[owner]
  if not strings or type(module) ~= "table" or type(module.GetInfoText) ~= "function" then return end
  local saved = {}
  for _, key in ipairs(KEYS) do
    saved[key] = _G["AUCTIONATOR_L_" .. key]
    if strings[key] then _G["AUCTIONATOR_L_" .. key] = strings[key] end
  end
  local ok, text = pcall(module.GetInfoText)
  for _, key in ipairs(KEYS) do _G["AUCTIONATOR_L_" .. key] = saved[key] end
  if ok and type(text) == "string" then return text end
end

local function SetSearch(frame, text)
  local button = frame.SearchButton
  if type(text) == "string" and addon.CanChange(button) and button.SetText then
    button:SetText(text)
    if button.FitToText then button:FitToText() end
  end
end

local function Repaint(frame, owner)
  if not Ours() or not addon.CanChange(frame) then return end
  if InCombatLockdown() then
    pending[frame] = true
    return
  end
  pending[frame] = nil
  local original = Original(frame)
  addon.RefreshProfessionFonts(frame, original)
  if original then
    local text = InfoText(owner)
    if text and addon.CanChange(frame.Total) and frame.Total.SetText then
      frame.Total:SetText(text)
      englishPanels[frame] = true
      SetSearch(frame, English() and English().SEARCH)
    end
  elseif englishPanels[frame] then
    -- UpdateTotal už vykreslil český souhrn. Zbývá vrátit text tlačítka.
    englishPanels[frame] = nil
    SetSearch(frame, AUCTIONATOR_L_SEARCH)
  end
end

local function Redraw(frame)
  if not Ours() or not addon.CanChange(frame) then return end
  if InCombatLockdown() or not frame:IsVisible() then
    pending[frame] = true
    return
  end
  pcall(frame.UpdateTotal, frame)
end

local function Attach()
  if not Ours() or InCombatLockdown() then return end
  for _, panel in ipairs(PANELS) do
    local frame = _G[panel.name]
    if type(frame) == "table" and not hooked[frame] and addon.CanChange(frame)
      and type(frame.UpdateTotal) == "function" then
      hooked[frame] = true
      local owner = panel.owner
      hooksecurefunc(frame, "UpdateTotal", function(self) Repaint(self, owner) end)
      frame:HookScript("OnShow", function(self)
        if pending[self] then Redraw(self) end
      end)
      Repaint(frame, owner)
    end
  end
end

-- Změnu vlajky skryté okno převezme až při otevření.
local function Changed(event)
  local reasons = type(event) == "table" and event.reasons
  if type(reasons) ~= "table" or not (reasons.windows or reasons.preferences or reasons.ready) then return end
  for _, panel in ipairs(PANELS) do
    local frame = _G[panel.name]
    if frame and hooked[frame] then Redraw(frame) end
  end
end

local function Subscribe()
  if subscribed then return end
  local core = Core()
  if core and type(core.Subscribe) == "function" then
    local ok, unsubscribe = pcall(core.Subscribe, Changed)
    subscribed = ok and unsubscribe ~= nil
  end
end

local function Install()
  if not Auctionator or not Ours() or InCombatLockdown() then return end
  for _, panel in ipairs(PANELS) do
    local module = Auctionator[panel.owner]
    if type(module) == "table" and type(module.Initialize) == "function" and not hooked[panel.owner] then
      hooked[panel.owner] = true
      hooksecurefunc(module, "Initialize", Attach)
    end
  end
  Attach()
  Subscribe()
end

local events = CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("PLAYER_REGEN_ENABLED")
events:SetScript("OnEvent", function(_, event, name)
  if (event == "ADDON_LOADED" and name == "Auctionator") or event == "PLAYER_LOGIN" then
    Install()
  elseif event == "PLAYER_REGEN_ENABLED" then
    Install()
    for frame in pairs(pending) do Redraw(frame) end
  end
end)
