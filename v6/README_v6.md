# v6: 1단계 - 최소 부팅 dts, config, 빌드 스크립트

## 검증 상태
- dts 4종(rev00/01/04/05): dtc 컴파일 성공
- mkboot.py: boot.img 패킹 동작 확인 (FP3 Image로 형식만 시험, 부팅 불가 이미지)
- 커널 빌드, 0001/0002 적용, 실기기 부팅: 미확인

## GitHub에 올리기 (저장소 루트 기준)
1. 이 폴더 전체를 `v6/`로 업로드
2. `v6/.github/workflows/t713.yml` 내용을 루트 `.github/workflows/t713.yml`로 생성
3. Actions > "T713 4.9 stage1" > Run workflow
4. 결과물 `t713-stage1` zip을 채팅에 올리기 (실패해도 build.log 포함)

## dts에 넣은 것
CPU 8개(PSCI), GIC, 타이머, 예약 메모리, ramoops, pinctrl, UART, watchdog,
재부팅, SMEM/RPM, s2 레귤레이터, GCC 클럭

## 아직 없는 것
CPU 클럭(cpufreq), eMMC, USB, 화면, GPU, 배터리/충전

## 이 단계의 기대 결과
화면과 adb는 동작하지 않음. 커널 로그만 확인하는 단계.
boot.img를 굽기 전에 TWRP에서 현재 boot를 반드시 백업.

## v6.1 수정
삼성 로고 무한 재부팅: 커널(BSS 포함 43.8MB)이 tags(0x81e00000)/ramdisk(0x82000000) 주소를 덮음.
tags=0x83000000, ramdisk=0x83200000 로 이동 (tools/mkboot.py). 실기기 확인 전.
