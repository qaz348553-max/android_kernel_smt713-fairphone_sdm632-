# v9: 순정 DTB 기반 유지 + eMMC 노드 정리 + 심볼 저장

## v8을 접은 이유
v8은 DTB를 dts에서 직접 빌드하게 바꿨지만, 정리 문서에 "직접 만든 DTB는 부트로더에서 멈춤"이 기록돼 있음.
v9는 다시 dtb-stock(순정 DTB 기반)을 쓴다. v8의 sdc1 pinctrl / 새 sdhci 노드는 쓰지 않는다.

## ramoops에서 새로 확인한 것 (v7b)
- eMMC 자체는 올라옴: `mmc0: eMMC FW version: 0x03`, `CMDQ supported`까지 진행.
  pinctrl 실패 메시지는 GPIO 폴백일 뿐이라 원인이 아니었음 (sdc1 핀은 부트로더가 이미 설정).
- 그 직후 NULL 포인터(주소 0x30) 역참조로 Oops: 실패 명령은 `ldr x1,[x0,#0x30]` (x0 = 0).
  어떤 구조체 필드인지는 vmlinux 없이는 확정 불가.

## 바꾼 것
1. dtb-stock/*.dtb 4종: `/soc.0/sdhci@7824900`에서 아래 제거 (tools/patch_sdhci.sh, 바이너리 직접 수정)
   - ICE: `sdhc-msm-crypto`, `qcom,ice-clk-rates`, clocks/clock-names의 `ice_core_clk`
   - bus scaling: `qcom,bus-bw-vectors-bps`, `qcom,msm-bus,*`, `qcom,scaling-lower-bus-speed-mode`
   - PM-QoS: `qcom,cpu-affinity*`, `qcom,cpu-dma-latency-us`
   검증: 4개 DTB 모두 변경은 이 노드의 15줄뿐 (나머지는 원본과 동일).
2. build.sh: `out/System.map`과 `out/vmlinux.gz`를 out/t713/에 저장 (Actions 산출물에 포함됨).

## 이 수정이 맞는지는 모름
위 속성들은 sdhci_msm의 ICE / bus-scaling 경로가 쓰는 포인터들이라 NULL 원인 후보일 뿐, 확정이 아님.
실패하면 ramoops와 함께 `vmlinux.gz`, `System.map`을 올려주면 정확한 줄을 바로 찾을 수 있음.

## 부작용 가능성
- ICE 제거: eMMC 인라인 암호화를 쓰지 않음. 이번 목표는 adb 확인까지라 영향 없음. 이후 암호화된 /data가 필요하면 다시 복원.
- bus scaling 제거: eMMC 속도 상한이 낮아질 수 있음.

## 테스트
1. v6 폴더 교체 후 push, Actions 실행
2. 결과의 out/t713에서 dtb로 boot.img 제작 (기존 mkboot.py 방식 그대로)
3. 플래시 전 현재 boot.img 백업
