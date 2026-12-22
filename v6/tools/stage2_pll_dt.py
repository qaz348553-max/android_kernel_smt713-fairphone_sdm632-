#!/usr/bin/env python3
"""화면 2a단계: DSI PLL0/1 노드 활성화. 입력은 v14(stage1 적용) DTB.
사용: python3 stage2_pll_dt.py in.dtb [out.dtb]"""
import sys
from stage1_display_dt import parse, build, s

root, rsv, ver, lc, bcpu = parse(open(sys.argv[1], 'rb').read())
soc = root.kid('soc.0')
for n in ('qcom,mdss_dsi_pll@1a94a00', 'qcom,mdss_dsi_pll@1a96a00'):
    soc.kid(n).set('status', s('okay'))
open(sys.argv[-1], 'wb').write(build(root, rsv, ver, lc, bcpu))
