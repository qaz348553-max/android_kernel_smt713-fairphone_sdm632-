# v15: 화면 2a단계 (DSI PLL)

## 변경
- patches/0006: 스톡 3.10의 28nm **HPM** DSI PLL 드라이버를 4.9로 이식 (`qcom,mdss_dsi_pll_8976`).
  스톡 8976은 LPM이 아니라 HPM. LKDET_CFG0/1 레지스터 정의 추가.
- build.sh: 0006 자동 적용
- dtb-stock 4종: DSI PLL0/1 status=okay (tools/stage2_pll_dt.py)
- mdss_mdp / DSI ctrl / 패널은 아직 disabled

## 검증
- drivers/clk/msm/mdss/ 컴파일 통과(GCC 11). 전체 빌드와 실기기는 미검증.

## 확인
adb root; adb shell dmesg > dmesg15.txt
- 성공: "Registered DSI PLL:0 clocks successfully", PLL:1, "Failed to get pclk0 source" 반복이 사라짐, adb 유지
- 화면은 여전히 꺼짐(정상)
- 실패: v14 boot.img로 복구 전에 getlog 먼저
