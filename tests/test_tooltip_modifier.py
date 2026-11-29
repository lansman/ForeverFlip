"""The full ForeverFlip report is shown only while Ctrl is held."""

import unittest

import lupa.lua51 as lupa

from test_addon import HERE, SETUP, toc_files


class TooltipModifierTests(unittest.TestCase):
    def test_ctrl_opens_and_closes_market_report(self):
        lua = lupa.LuaRuntime(unpack_returned_tuples=True)
        lua.execute((HERE / "mock.lua").read_text(encoding="utf-8"))
        lua.execute("ctrl=false; function IsControlKeyDown() return ctrl end")
        for path in toc_files():
            lua.execute(path.read_text(encoding="utf-8"))
        lua.execute("fire('ADDON_LOADED','ForeverFlip')")
        lua.execute(SETUP + r'''
            fire('AUCTION_HOUSE_SHOW')
            ForeverFlip.UI.frame:Show()
            fullScan()
            GameTooltip.itemLink=link(10)
            function GameTooltip:IsTooltipType() return true end
            function GameTooltip:RefreshData()
                tooltipLines={}
                tooltipCalls[1](self)
            end
            GameTooltip:RefreshData()
            assert(#tooltipLines==0,'normal tooltip has no ForeverFlip report')
            ctrl=true
            local modifier=ForeverFlip.UI.tooltipModifierFrame
            assert(modifier and modifier.events.MODIFIER_STATE_CHANGED)
            modifier.scripts.OnEvent(modifier,'MODIFIER_STATE_CHANGED','LCTRL')
            assert(#tooltipLines>2 and tooltipLines[1]:find('FOREVER FLIP'),
                'Ctrl immediately opens the full report')
            ctrl=false
            modifier.scripts.OnEvent(modifier,'MODIFIER_STATE_CHANGED','LCTRL')
            assert(#tooltipLines==0,'releasing Ctrl returns to the short tooltip')
        ''')


if __name__ == "__main__":
    unittest.main()
