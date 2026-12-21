# v7: USB core_reset
- 0004: GCC(8976)에 reset controller 등록 (USB_HS_BCR, USB2_HS_PHY_ONLY_BCR, QUSB2_PHY_BCR). 컴파일 확인함.
- dtb-stock/: testM의 DTB(soc.0, eMMC pinctrl, reserved-memory 수정 포함) + usb 노드에 resets/reset-names 추가. 4개 모두 dtc 확인함.
- build.sh: 0004 적용, dtb-stock을 out/t713/에 복사 (v6 minimal dtb를 덮어씀)
- 미확인: 전체 링크, 실기기 부팅
