# v10: eMMC Oops 원인 확정 및 수정 (0005)

## 원인 (v9 빌드의 vmlinux로 v7b ramoops를 해독해 확정)
- System.map 주소 일치 확인: `sdhci_msm_set_clock = ffffff8008c27654`, Oops PC = +0x374.
- addr2line: PC는 `drivers/mmc/host/sdhci-msm.c:1491`, 함수 `sdhci_msm_config_pinctrl_drv_type`.
- 코드: `if (clock > 150000000) if (pdata->pctrl_data->pins_drv_type_200MHz)` 에서
  `pdata->pctrl_data`가 NULL (x0=0, 오프셋 0x30).
- 왜 NULL인가: DT에 pinctrl이 없어서 probe에서 `Parsing Pinctrl failed with -19`로
  pctrl_data가 만들어지지 않음. eMMC가 200MHz(HS200)로 올리려는 순간 NULL을 역참조.
- 즉 "pinctrl 때문"이라는 처음 가설이 맞았고, v9에서 한 ICE/bus-scaling 제거는 원인과 무관했음.

## 바꾼 것
1. `patches/0005-sdhci-msm-null-pctrl-data.patch`: `sdhci_msm_config_pinctrl_drv_type()` 시작에
   `if (!pdata->pctrl_data) return 0;` 추가 (원본 소스에 git apply --check 통과).
2. `build.sh`: 0005 적용 + 적용 실패 시 중단.
3. `dtb-stock/*.dtb`: v9의 eMMC 노드 정리를 되돌려 v7b 원본으로 복원 (필요 없는 변경 제거).
4. `System.map`, `vmlinux.gz` 저장은 유지 (다음 Oops 해독용; vmlinux.gz가 약 145MB라 용량 큼).
   필요 없어지면 build.sh의 `gzip -c out/vmlinux ...` 줄을 지우면 됨.

## 확인된 것 / 아닌 것
- ramoops에 ION 패닉은 없음 (`ION heap system created`), DTB의 ion 노드도 heap@25 하나뿐 -> ION 수정은 이미 반영됨.
- 이 수정으로 eMMC 이후 단계(마운트, init, USB/adb)까지 가는지는 아직 모름. 다른 NULL이 더 있을 수 있음.
- pinctrl 없이 동작하므로 eMMC 드라이브 세기 설정은 부트로더 값 그대로 (200MHz 안정성은 실기기 확인 필요).
