# v12: USB 케이블 감지 우회

- v11 로그: UDC msm_hsusb 등록, 상태 "not attached"
- 원인(소스 기준): otg-control=PMIC인데 4.9에 VBUS 통지 연결이 없음
- 수정: usb@78db000의 qcom,hsusb-otg-mode 3->1(peripheral), otg-control 2->3(user). 항상 연결됨으로 처리
- 임시 조치: USB OTG(호스트) 사용 불가. PMIC/MUIC 감지 포팅 후 되돌릴 것
- 실기기 미확인
