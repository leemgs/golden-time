<p align="center">
  <img src="assets/repo-logo.svg" alt="golden-time logo" width="100%">
</p>

# Introduction

이 프로젝트는 스마트 팩토리를 위하여 딥러닝 Speech API와 IOT 센서 주변장치 (예: Motion Sensor)를 이용하여 무인 공장 자동 관리 시스템을 개발하기 위한 소스들을 구성하고 있다. 

> 📊 **문서·시각화 대시보드:** [docs/README.md](docs/README.md) — 시스템 아키텍처, 웹앱·DB·카메라·문서 집계, 저장소 구성 SVG 4장과 문서 정리.


# 디렉터리 구조

```text
golden-time/
├── index.html          # 5초 후 webapp/home.php 로 이동하는 시작 페이지
├── launcher.c          # Apache 재시작 + PIR 센서 프로그램 실행 런처 (launcher: 미리 빌드된 ARM 32bit 바이너리)
├── webapp/             # PHP 웹 응용 프로그램 (회원가입/로그인, 음성(audio)·이벤트 파일 업로드/목록/삭제/다운로드)
│   ├── webapp_config.php       # DB 접속 정보, 테이블 이름, 업로드 제한 설정
│   └── google-speech-api.sh    # 업로드한 음성 파일을 Google Speech API로 텍스트 변환
├── sensor/             # Python 2 PIR 모션 센서 프로그램 (detector.py, module_play.py, config_sensor.py, 테스트 스크립트)
├── audio/              # 업로드된 음성 파일 저장 폴더 (날짜별 하위 폴더)
├── mysql/              # MySQL 접속/DB·테이블 생성 스크립트(config.py, 1~3-*.py)와 sbdb 백업 덤프(*.sql)
├── camera/             # OpenCV 얼굴 인식 실험 (build-face-dataset, opencv-face-recognition-hog, opencv-face-recognition-ssd)
├── doc/                # Raspberry Pi 설정, Google Speech API, Grafana 등 설명 문서
├── fonts/, pic/        # 웹 폰트, 데모/아이디어 이미지
└── trash/              # 이전 테스트용 파일
```

# 요구 사항

* Raspberry Pi 3 + Raspbian OS, PIR Motion Sensor (GPIO 핀 번호는 `sensor/config_sensor.py`의 `GPIO_PIN_NO`, 기본 11번)
* Apache 웹서버, PHP(mysqli), MySQL/MariaDB (DB 이름 `sbdb`)
* Python 2 + `RPi.GPIO`, `python-mysqldb` (sensor/, mysql/ 스크립트는 Python 2 문법입니다)
* 음성 재생: `mplayer` 또는 `vlc` (`sensor/detector.py` 주석 참고)
* 음성 변환(선택): `ffmpeg`, PHP, Google Cloud Speech-to-Text 샘플(`webapp/google-speech-api.sh` 안의 경로 참고)
* 얼굴 인식(선택): OpenCV 및 각 `camera/*` 스크립트가 사용하는 Python 패키지

# 설치 방법

### Raspberry Pi3 개발보드에 OS 설치
제일먼저 [doc](doc/) 폴더에 업로드 한 문서를 읽으십시오. 그리고 Raspberry Pi3 장치에 Raspbian OS를 설치하십시오.


### 무인자동화시스템 소프트웨어 설치
무인자동화시스템는 Python (모션 인식 프로그램) 및 PHP (웹 응용 프로그램) 언어를 이용하여 개발하였습니다.
다음과 같이 설치하십시오.

```bash
# windows10 PC에서 mobaxterm 소프트웨어로 ssh 세션을 실행하십시오

$ cd /var/www/html
$ sudo apt -y remove nano
$ sudo apt -y install git vim
$ sudo update-alternatives --set editor /usr/bin/vim.tiny
$ git clone https://github.com/hjoon0510/golden-time.git
$ cd ./golden-time
$ sudo chown -R www-data:www-data /var/www/html/golden-time/audio/

```

Apache 사용자(`www-data`)에게 전체 명령의 비밀번호 없는 sudo 권한을 부여하지 마십시오. 런처는 관리자 계정에서 실행하십시오.

### 설정
설치 위치는 `/var/www/html/golden-time`을 기준으로 합니다(`sensor/config_sensor.py`의 `folder`, `launcher.c`의 센서 경로).
환경에 맞게 아래 설정 값을 수정하십시오. (값은 각 파일에 있습니다.)

* `webapp/webapp_config.php`: `$db_host`, `$db_name`, `$db_user`, `$db_pass`, `$table_name_audio`, `$table_name_event`, `$max_audio_file`, `$max_file_size`
* `sensor/config_sensor.py`: `folder`, `GPIO_PIN_NO`, `search_path`, `play_break_time_sec`, `host`, `user`, `password`, `db`
* DB 비밀번호는 파일에 쓰지 않고 환경 변수 `DB_PASSWORD`로 지정합니다 (`webapp/webapp_config.php`, `mysql/config.py`, `sensor/config_sensor.py`가 모두 이 값을 읽음). 웹 서버(Apache)와 센서 스크립트를 실행하는 쉘 양쪽에 설정하십시오.
* `mysql/config.py`: MySQL 접속 정보 (mysql/ 스크립트용)

DB는 `mysql/2-create-mysql-db.py`, `mysql/3-create-mysql-table.py`로 만들거나 `mysql/sbdb-*.sql` 덤프로 복원할 수 있습니다.

# 실행방법
웹 응용 프로그램 및 PIR Motion Sensor 프로그램을 시작하는 방법에 대해 설명합니다. 무인자동화시스템 소프트웨어는 launcher라는 프로그램을 통해서 부팅시마다 자동으로 실행됩니다. 그러므로, 아래처럼 gcc 명령으로 launcher.c를 컴파일하여주세요. 그 다음으로  컴파일하여 생성된 `launcher` 파일을 실행만 하면 됩니다.
```bash
$ cd /var/www/html/golden-time
$ gcc launcher.c -o launcher 
$ ./launcher
$ firefox http://{rpi_ip_address}/golden-time/
```

`launcher`는 `sudo systemctl daemon-reload`, `sudo systemctl restart apache2`를 실행한 뒤 `/var/www/html/golden-time/sensor/detector.py`를 포그라운드로 실행합니다(CTRL+C로 종료). 명령 실행 실패 시 오류 메시지와 함께 0이 아닌 종료 상태를 반환하고 이후 단계를 실행하지 않습니다.

PIR 센서 프로그램만 따로 실행하려면:
```bash
$ cd /var/www/html/golden-time/sensor
$ ./detector.py
```
`detector.py`는 모션이 감지되면 `audio/<YYYYMMDD>/` 폴더에서 현재 시각(10분 단위)에 해당하는 `YYYYMMDDHHMM*.m4a` 파일을 찾아 재생합니다.

### 얼굴 인식 (camera/)
```bash
# HOG 방식 (Raspberry Pi)
$ cd camera/opencv-face-recognition-hog
$ ./01-encoding.sh && ./02-run.sh

# SSD + OpenFace 임베딩 방식
$ cd camera/opencv-face-recognition-ssd
$ ./01-dataset.sh && ./02-train.sh && ./03-run-camera.sh
```

# 테스트
런처는 아래의 모의 명령 테스트로 실제 서비스나 센서를 실행하지 않고 오류 처리를 확인할 수 있습니다. 문법 확인 예:
```bash
$ for f in $(find webapp trash -name '*.php'); do php -l "$f"; done
$ gcc -Wall -fsyntax-only launcher.c
$ sh tests/test_launcher.sh
$ python2 -m py_compile sensor/*.py mysql/*.py
```

# 참고 사항
* 웹 응용 프로그램은 사용자 입력을 SQL 문에 직접 넣는 부분이 있고 비밀번호를 평문으로 비교합니다. 외부망에 공개하지 말고 내부 데모 환경에서만 사용하십시오.

# 참고자료
* 라즈베리파이로 시작하는 핸드메이드 IoT, https://github.com/bjpublic/raspberrypi
* 라즈베리파이 커뮤니티 사이트, https://www.raspberrypi.org/community/


