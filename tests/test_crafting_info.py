"""Font a vlajka v okně profese. Klientské API je simulované."""
import unittest
import zipfile

from lupa.lua51 import LuaRuntime

from test_fonts import FONT_PATH, MOCKS, ROOT

PANEL = r'''
AUCTIONATOR_L_TO_CRAFT_COLON = "K výrobě:"
AUCTIONATOR_L_PROFIT_COLON = "Zisk:"
AUCTIONATOR_L_SEARCH = "Hledat"
AUCTIONATOR_LOCALES = {enUS = function()
  return {TO_CRAFT_COLON = "To Craft:", PROFIT_COLON = "Profit:", SEARCH = "Search",
    PROFIT_WARNING_AGE = "(old)", PROFIT_WARNING_MISSING = "(missing)",
    PROFIT_WARNING_NOT_EXACT_ITEM = "(not exact)"}
end}
TradeSkillFrame = CreateFrame("Frame", "TradeSkillFrame")
CraftFrame = CreateFrame("Frame", "CraftFrame")

local templates = {
  AuctionatorCraftingInfoFrameTemplate = AuctionatorCraftingInfoFrameMixin,
  AuctionatorEnchantInfoFrameTemplate = AuctionatorEnchantInfoFrameMixin,
}
local create = CreateFrame
function CreateFrame(kind, name, parent, template)
  local frame = create(kind, name, parent)
  frame.parent = parent
  if not templates[template] then return frame end
  frame.Total = Label(frame, "")
  frame.SearchButton = Button(nil, frame)
  frame.SearchButton.SetText = function(self, text) self.text = text end
  frame.SearchButton.text = AUCTIONATOR_L_SEARCH
  frame.shown = true
  frame.IsVisible = function(self) return self.shown end
  frame.SetHeight = function(self, height) self.height = height end
  frame.AdjustPosition = function() end
  frame.UpdateTotal = templates[template].UpdateTotal
  frame.Total.SetText = function(self, text)
    self.text = text
    frame.updates = (frame.updates or 0) + 1
  end
  frame:UpdateTotal()
  return frame
end

Auctionator.CraftingInfo.GetInfoText = function()
  return AUCTIONATOR_L_TO_CRAFT_COLON .. " 85\n" .. AUCTIONATOR_L_PROFIT_COLON .. " 0", 2
end
Auctionator.EnchantInfo.GetInfoText = function()
  return AUCTIONATOR_L_TO_CRAFT_COLON .. " 50"
end
'''

CORE = r'''
original = false
listeners = {}
AzerothCeskyAPI = {GetInterface = function(version)
  if version ~= 1 then return nil end
  return {
    IsWindowOriginal = function(frame)
      if frame == "boom" then error("unreadable") end
      local seen = frame
      while seen do
        if seen == TradeSkillFrame or seen == CraftFrame then return original end
        seen = seen.parent
      end
      return false
    end,
    Subscribe = function(callback) table.insert(listeners, callback); return function() end end,
  }
end}
function Notify(reason)
  for _, callback in ipairs(listeners) do callback({reasons = {[reason] = true}}) end
end
'''


class CraftingInfoTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute(MOCKS)
        self.lua.execute("Auctionator.CraftingInfo = {}; Auctionator.EnchantInfo = {}")
        with zipfile.ZipFile(ROOT / ".cache/Auctionator-357.zip") as archive:
            for directory in ("Source_Classic/CraftingInfo", "Source_Vanilla/EnchantInfo"):
                for filename in ("Mixins/Frame.lua", "Main.lua"):
                    self.lua.execute(archive.read(f"Auctionator/{directory}/{filename}").decode("utf-8-sig"))
        self.lua.execute(PANEL)

    def load(self, core=True):
        if core:
            self.lua.execute(CORE)
        addon = self.lua.table()
        for module in ("Fonts", "CraftingInfo"):
            self.lua.execute((ROOT / f"addon/AAzerothAuctionator/{module}.lua").read_text(), "AAzerothAuctionator", addon)
        self.lua.execute('Event("ADDON_LOADED", "Auctionator"); Flush()')

    def text(self):
        return self.lua.eval("AuctionatorCraftingInfo.Total.text")

    def test_panel_created_with_the_profession_window_gets_the_czech_font(self):
        self.load()
        self.lua.execute('Auctionator.CraftingInfo.Initialize(); Flush()')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Total.path"), FONT_PATH)
        self.assertEqual(self.lua.eval("TradeSkillFrame.regions[1]"), None)

    def test_recipe_update_restores_czech_font_and_covers_a_late_region(self):
        self.load(core=False)
        self.lua.execute('Auctionator.CraftingInfo.Initialize(); Flush()')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Total.path"), FONT_PATH)
        self.lua.execute(r'''
          local frame = AuctionatorCraftingInfo
          local setText = frame.Total.SetText
          frame.Total.SetText = function(self, text)
            setText(self, text)
            self:SetFont("Fonts\\Replacement.ttf", 14, "")
            frame.Extra = Label(CreateFrame("Frame", nil, frame), "Další náklady: 85")
          end
          frame:UpdateTotal()
        ''')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Total.path"), FONT_PATH)
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Total.size"), 14)
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Total.flags"), "")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Extra.path"), FONT_PATH)

    def test_flag_on_keeps_czech_and_grey_flag_redraws_in_english(self):
        self.load()
        self.lua.execute('''
          Auctionator.CraftingInfo.Initialize()
          Auctionator.EnchantInfo.Initialize()
          Flush()
        ''')
        self.assertEqual(self.text(), "K výrobě: 85\nZisk: 0")
        self.assertEqual(self.lua.eval("AuctionatorEnchantInfoFrame.Total.path"), FONT_PATH)
        self.lua.execute('''
          original = true; Notify("windows")
          Event("AUCTION_HOUSE_SHOW"); Flush()
        ''')
        self.assertEqual(self.text(), "To Craft: 85\nProfit: 0")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.SearchButton.text"), "Search")
        self.assertEqual(self.lua.eval("AuctionatorEnchantInfoFrame.Total.text"), "To Craft: 50")
        for panel in ("AuctionatorCraftingInfo", "AuctionatorEnchantInfoFrame"):
            self.assertEqual(self.lua.eval(f"{panel}.Total.path"), "Fonts\\FRIZQT__.TTF")
            for state in ("Normal", "Highlight", "Disabled"):
                self.assertEqual(self.lua.eval(f"{panel}.SearchButton.{state}.path"), "Fonts\\FRIZQT__.TTF")
        # Anglické překreslení vrací české hodnoty do globálního katalogu.
        self.assertEqual(self.lua.eval("AUCTIONATOR_L_TO_CRAFT_COLON"), "K výrobě:")
        self.lua.execute('AuctionatorCraftingInfo:UpdateTotal()')
        self.assertEqual(self.text(), "To Craft: 85\nProfit: 0")
        self.lua.execute('original = false; Notify("windows")')
        self.assertEqual(self.text(), "K výrobě: 85\nZisk: 0")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.SearchButton.text"), "Hledat")
        self.assertEqual(self.lua.eval("AuctionatorEnchantInfoFrame.Total.path"), FONT_PATH)
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.SearchButton.Highlight.path"), FONT_PATH)

    def test_hidden_panel_is_not_updated_and_unrelated_reasons_are_ignored(self):
        self.load()
        self.lua.execute('Auctionator.CraftingInfo.Initialize(); AuctionatorCraftingInfo.shown = false')
        before = self.lua.eval("AuctionatorCraftingInfo.updates")
        self.lua.execute('original = true; Notify("windows"); Notify("quests")')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.updates"), before)
        self.lua.execute('AuctionatorCraftingInfo.shown = true; Notify("quests")')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.updates"), before)
        self.lua.execute('AuctionatorCraftingInfo:Fire("OnShow")')
        self.assertEqual(self.text(), "To Craft: 85\nProfit: 0")

    def test_combat_defers_the_flag_redraw_until_regen(self):
        self.load()
        self.lua.execute('Auctionator.CraftingInfo.Initialize(); combat = true')
        before = self.lua.eval("AuctionatorCraftingInfo.updates")
        self.lua.execute('original = true; Notify("windows"); Flush()')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.updates"), before)
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Total.path"), FONT_PATH)
        self.lua.execute('combat = false; Event("PLAYER_REGEN_ENABLED")')
        self.assertEqual(self.text(), "To Craft: 85\nProfit: 0")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfo.Total.path"), "Fonts\\FRIZQT__.TTF")

    def test_panel_created_during_combat_gets_its_font_after_regen(self):
        self.load()
        self.lua.execute('combat = true; Auctionator.EnchantInfo.Initialize(); Flush()')
        self.assertEqual(self.lua.eval("AuctionatorEnchantInfoFrame.Total.writes"), 0)
        self.assertIsNone(self.lua.eval("AuctionatorEnchantInfoFrame.scripts.OnShow"))
        self.lua.execute('combat = false; Event("PLAYER_REGEN_ENABLED")')
        self.assertEqual(self.lua.eval("AuctionatorEnchantInfoFrame.Total.path"), FONT_PATH)

    def test_without_the_main_addon_or_its_flag_api_the_panel_stays_czech(self):
        self.load(core=False)
        self.lua.execute('Auctionator.CraftingInfo.Initialize(); AuctionatorCraftingInfo:UpdateTotal()')
        self.assertEqual(self.text(), "K výrobě: 85\nZisk: 0")
        self.lua.execute('AzerothCeskyAPI = {GetInterface = function() return {Subscribe = function() end} end}')
        self.lua.execute('AuctionatorCraftingInfo:UpdateTotal()')
        self.assertEqual(self.text(), "K výrobě: 85\nZisk: 0")

    def test_another_translation_override_disables_the_redraw(self):
        self.load()
        self.lua.execute('''
          Auctionator.CraftingInfo.Initialize()
          AUCTIONATOR_LOCALES_OVERRIDE = function() return {} end
          original = true; Notify("windows")
        ''')
        self.assertEqual(self.text(), "K výrobě: 85\nZisk: 0")


PROFESSIONS = r'''
AUCTIONATOR_L_TO_CRAFT_COLON = "K výrobě:"
AUCTIONATOR_L_PROFIT_COLON = "Zisk:"
AUCTIONATOR_L_CHEAPEST_QUALITY_COST_COLON = "Náklady s nejlevnější kvalitou:"
AUCTIONATOR_L_SEARCH = "Hledat"
AUCTIONATOR_LOCALES = {enUS = function()
  return {TO_CRAFT_COLON = "To Craft:", PROFIT_COLON = "Profit:", SEARCH = "Search",
    CHEAPEST_QUALITY_COST_COLON = "Cheapest Quality Cost:",
    PROFIT_WARNING_AGE = "(old)", PROFIT_WARNING_MISSING = "(missing)",
    PROFIT_WARNING_NOT_EXACT_ITEM = "(not exact)"}
end}
TradeSkillFrame = CreateFrame("Frame", "TradeSkillFrame")
ProfessionsFrame = CreateFrame("Frame", "ProfessionsFrame")
ProfessionsFrame.CraftingPage = {SchematicForm = CreateFrame("Frame", nil, ProfessionsFrame)}
ProfessionsFrame.CraftingPage.SchematicForm.parent = ProfessionsFrame

local create = CreateFrame
function CreateFrame(kind, name, parent, template)
  local frame = create(kind, name, parent)
  frame.parent = parent
  if template ~= "AuctionatorCraftingInfoProfessionsFrameTemplate" then return frame end
  frame.GetParent = function(self) return self.parent end
  frame.Total = Label(frame, "")
  frame.SearchButton = Button(nil, frame)
  frame.SearchButton.SetText = function(self, text) self.text = text end
  frame.SearchButton.text = AUCTIONATOR_L_SEARCH
  frame.shown = true
  frame.IsVisible = function(self) return self.shown end
  frame.SetHeight = function(self, height) self.height = height end
  frame.UpdateTotal = AuctionatorCraftingInfoProfessionsFrameMixin.UpdateTotal
  frame.Total.SetText = function(self, text)
    self.text = text
    frame.updates = (frame.updates or 0) + 1
  end
  frame:UpdateTotal()
  return frame
end

-- Skutečné GetInfoText potřebuje recepty klienta; tvar volání zůstává stejný.
Auctionator.CraftingInfo.GetInfoText = function(schematicForm, showProfit)
  assert(schematicForm == ProfessionsFrame.CraftingPage.SchematicForm, "schematic form")
  local text = AUCTIONATOR_L_TO_CRAFT_COLON .. " 318\n" .. AUCTIONATOR_L_CHEAPEST_QUALITY_COST_COLON .. " 318"
  if showProfit then text = text .. "\n" .. AUCTIONATOR_L_PROFIT_COLON .. " 197" end
  return text, showProfit and 3 or 2
end
'''


class ProfessionsCraftingInfoTests(unittest.TestCase):
    """Forever (IsForever) staví panel výroby do ProfessionsFrame z větve Mainline."""

    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute(MOCKS)
        self.lua.execute("Auctionator.CraftingInfo = {}; Auctionator.Constants = {IsForever = true}")
        with zipfile.ZipFile(ROOT / ".cache/Auctionator-357.zip") as archive:
            for filename in ("Mixins/Professions.lua", "Professions.lua"):
                source = archive.read(f"Auctionator/Source_Mainline/CraftingInfo/{filename}").decode("utf-8-sig")
                self.lua.execute(source)
        self.lua.execute(PROFESSIONS)
        self.lua.execute(CORE)
        addon = self.lua.table()
        for module in ("Fonts", "CraftingInfo"):
            self.lua.execute((ROOT / f"addon/AAzerothAuctionator/{module}.lua").read_text(), "AAzerothAuctionator", addon)
        self.lua.execute('Event("ADDON_LOADED", "Auctionator"); Flush()')
        self.lua.execute("CraftFrame = ProfessionsFrame")

    def text(self):
        return self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.Total.text")

    def test_professions_panel_gets_czech_font_on_creation_and_after_redraw(self):
        self.lua.execute('Auctionator.CraftingInfo.InitializeProfessionsFrame(); Flush()')
        self.assertEqual(self.text(), "K výrobě: 318\nNáklady s nejlevnější kvalitou: 318\nZisk: 197")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.Total.path"), FONT_PATH)
        self.lua.execute(r'''
          local frame = AuctionatorCraftingInfoProfessionsFrame
          frame.Total:SetFont("Fonts\\FRIZQT__.TTF", 12, "")
          frame:UpdateTotal()
        ''')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.Total.path"), FONT_PATH)

    def test_generic_discovery_leaves_the_flagged_panel_alone(self):
        self.lua.execute('Auctionator.CraftingInfo.InitializeProfessionsFrame(); original = true; Notify("windows")')
        self.lua.execute('Event("AUCTION_HOUSE_SHOW"); Flush()')
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.Total.path"), "Fonts\\FRIZQT__.TTF")

    def test_grey_flag_redraws_professions_panel_in_english_and_back(self):
        self.lua.execute('Auctionator.CraftingInfo.InitializeProfessionsFrame(); Flush()')
        self.lua.execute('original = true; Notify("windows")')
        self.assertEqual(self.text(), "To Craft: 318\nCheapest Quality Cost: 318\nProfit: 197")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.SearchButton.text"), "Search")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.Total.path"), "Fonts\\FRIZQT__.TTF")
        self.assertEqual(self.lua.eval("AUCTIONATOR_L_CHEAPEST_QUALITY_COST_COLON"), "Náklady s nejlevnější kvalitou:")
        self.lua.execute('original = false; Notify("windows")')
        self.assertEqual(self.text(), "K výrobě: 318\nNáklady s nejlevnější kvalitou: 318\nZisk: 197")
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.Total.path"), FONT_PATH)
        self.assertEqual(self.lua.eval("AuctionatorCraftingInfoProfessionsFrame.SearchButton.text"), "Hledat")


if __name__ == "__main__":
    unittest.main()
