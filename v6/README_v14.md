# v14 (v13 수정): 화면 1단계 (SMMU / GDSC / gcc-mdss) — DTB만 변경, 커널 Image는 v12와 동일

## 로그(v12 dmesg)에서 확인한 것
- 화면 관련 노드가 스톡 DTB에서 전부 `status = "disabled"`: apps_iommu, gcc-mdss, DSI PLL, DSI ctrl, mdss_mdp, kgsl. 그래서 mdss 드라이버는 `mdss_dsi_status_init`만 찍고 probe 자체가 없음.
- `arm-smmu` 로그 없음. 스톡 DT의 `qcom,msm-smmu-v2`는 3.10 msm_iommu 형식이라 4.9에 대응 드라이버가 없음.
- `gdsc_mdss: disabling` (clock_late_init): GDSC는 이미 등록돼 있고 소비자가 없어 꺼진 것. 정상.
- gcc-mdss 드라이버(clock-gcc-8976.c)는 있으나 노드가 disabled라 probe 안 됨.

## 바꾼 것 (tools/stage1_display_dt.py, dtb-stock 4종에 적용 완료)
1. `/soc.0/qcom,iommu@1e00000`을 4.9 arm-smmu로 변환
   - compatible `qcom,smmu-v2`, `qcom,tz-device-id=APPS`(0x11 = 스톡 secure-id와 일치), `#iommu-cells=2`, `#global-interrupts=0`
   - `qcom,skip-init`, `qcom,enable-static-cb`, `qcom,use-3-lvl-tables`, `qcom,disable-atos`
   - 컨텍스트 뱅크 IRQ 32개 (스톡 ctx 노드 값 사용)
   - 3.10 ctx 자식 노드와 3.10 전용 속성 삭제, status okay
2. `/soc.0/qcom,gcc-mdss@1800000` status okay
- 그 외 변경 없음 (디컴파일 diff로 확인). mkboot.py는 cmdline 중복 추가만 수정.

## 추정한 값 (실기기 미검증)
- CB13/14/29/30 IRQ는 8953 패턴으로 추정, CB31은 임의값. 실제로 쓰는 CB는 MDP(CB8, CB23)라 영향 낮음.
- `qcom,qsmmu-v500` 대신 `qcom,smmu-v2`를 쓴 이유: v500은 TCU 레지스터(0x1ee2000, 8953 값)를 읽는데 8976 주소를 확인할 수 없음.
- v13 실패 원인: `qcom,enable-static-cb` 누락. 없으면 드라이버가 SMR에 쓰기를 시도하고(TZ 보호 영역) SError 패닉(arm_smmu_device_dt_probe). v14에서 추가.

## 성공/실패 판단 (adb shell dmesg | grep -iE "smmu|gcc-mdss|gdsc|iommu")
- 성공: `arm-smmu 1e00000.qcom,iommu` 관련 probe 메시지, 부팅 유지.
- 예상된 defer: gcc-mdss `Failed to get pclk0 source` (부모 DSI PLL이 2단계 작업이라 아직 없음).
- 실패: 부팅 중 재부팅/멈춤 → v12 boot.img로 복구 후 TWRP에서 getlog 또는 /sys/fs/pstore 로그 전달.

## 다음(2단계)
DSI PLL(`qcom,mdss_dsi_pll_8976` 드라이버, 4.9에는 8952/8953 계열만 있음) → gcc-mdss defer 해소 → mdss_mdp/DSI/패널 활성화. 커널 패치가 필요해 Actions 빌드가 필요함.
