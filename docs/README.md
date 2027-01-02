# golden-time docs

> **Golden Time** — 스마트 팩토리(무인 매장)를 위해 **딥러닝 Speech API + IoT 센서(PIR 모션 센서)** 로 무인 자동 관리 시스템을 만든 Raspberry Pi 3 프로젝트의 문서·시각화 허브입니다. 시스템은 `launcher`(C) → Apache/PHP 웹앱(`webapp/`, 33파일) + Python 2 PIR 센서(`sensor/`) → MySQL `sbdb`로 이어지며, 얼굴 인식 실험(`camera/`)과 Raspberry Pi 설치 문서(`doc/`)가 함께 들어 있습니다. 이 폴더의 SVG 4장은 저장소 파일을 실행 시점에 직접 세어/읽어 만든 것이며 새 측정은 없습니다.

![Golden Time 대시보드: PHP 33파일 2,461줄, DB 테이블 3개, PIR 알림 WAV 5개, audio_table 130행(08-13 덤프), 얼굴 이미지 HOG 30 / SSD 48, doc Markdown 11개](figures/goldentime-dashboard.svg)

<sub>📊 시스템 대시보드 ([`figures/make_figures.py`](figures/make_figures.py)): `webapp/*.php`, `camera/*/dataset/`, `mysql/sbdb-*.sql`의 INSERT 행, `sensor/pir_sound/wav/`, `doc/`를 실행 시점에 집계합니다.</sub>

## 한눈에 보기

| 항목 | 값 | 근거 |
|---|---|---|
| 대상 보드 | Raspberry Pi 3 + Raspbian, PIR 모션 센서(GPIO **11**, BOARD 번호) | `README.md` §요구 사항; `sensor/config_sensor.py` `GPIO_PIN_NO = 11` |
| 기동 | `gcc launcher.c -o launcher` → `./launcher` 가 `systemctl daemon-reload` · `restart apache2` 후 `sensor/detector.py`를 포그라운드 실행 | `launcher.c`; `README.md` §실행방법 |
| 웹앱 | Apache + PHP(mysqli) — **33개 PHP 파일 2,461줄** (audio 7 · event 7 · popup 8 · user 6 · 기타 5) | `webapp/*.php` 집계 |
| 센서 | Python 2 · `RPi.GPIO` — `detector.py` 167줄 · `module_play.py` 66줄 · `config_sensor.py` 23줄 | `sensor/*.py` |
| DB | MySQL/MariaDB `sbdb` — `audio_table`(9열) · `event_table`(8열) · `store_info`(4열) | `mysql/sbdb-*.sql` |
| 업로드 제한 | `max_audio_file = 5`개, `max_file_size = 5,242,880` B(5 MB) | `webapp/webapp_config.php` |
| 얼굴 인식 | HOG(`face_recognition`) 30장/3명 · SSD + OpenFace 48장/6신원 | `camera/opencv-face-recognition-{hog,ssd}/` |
| 문서 | `doc/` **13파일 2,193줄** (Markdown 11) · `doc/how-to-setup-rpi3-board.md` 1,062줄 | `doc/` 집계 |
| 테스트 | `tests/test_launcher.sh` — `system()`을 mock으로 바꿔 실패 12조합 확인 | `tests/test_launcher.sh` |
| 시각화 | **SVG 4장** + 표준 라이브러리 생성기 | [`figures/make_figures.py`](figures/make_figures.py) |

## 시스템 아키텍처와 데이터 흐름

![Golden Time 아키텍처: Raspberry Pi 3(PIR GPIO 11) → launcher(C) → detector.py → 파일명 시각 매칭 → cvlc 재생 + bell_number+1 → PHP 웹앱 → MySQL sbdb → Google Speech API → doc](figures/goldentime-architecture.svg)

<sub>근거: `README.md`, `launcher.c`, `sensor/detector.py`, `sensor/module_play.py`, `webapp/webapp_config.php`, `webapp/google-speech-api.sh`, `mysql/sbdb-*.sql`. `launcher`(미리 빌드된 ARM 32bit 바이너리)와 `launcher.c`가 함께 커밋되어 있습니다.</sub>

| 단계 | 동작 (코드에서 확인) | 설정값 |
|---|---|---|
| 모션 감지 | `GPIO.input(cfg.GPIO_PIN_NO) == 1` → 오늘 날짜 폴더 `audio/<YYYYMMDD>/` 스캔 | `search_path = "../audio/"`, `play_break_time_sec = 3` |
| 파일명 규칙 | `YYYYMMDDHHMM…m4a` 앞 12자리를 정수 시각으로 해석, `.m4a`만, 숫자가 아니면 건너뜀 | 예: `201808151130_food_store.m4a` → `201808151130` |
| 재생 창 | 현재 시각을 10분 단위로 내림(`current_time = (current_time/10)*10`)한 뒤 `current_time ≤ 파일시각 ≤ current_time+9` 이면 재생 | 10분 버킷 |
| 재생·기록 | `cvlc -A alsa,none --alsa-audio-device default <파일> vlc://quit` 실행 후 `UPDATE audio_table SET bell_number = bell_number + 1 WHERE name_save = …` | `module_play.py` |
| 웹앱 | 회원가입·로그인, 음성(`audio`)·이벤트(`event`) 파일 업로드·목록·삭제·다운로드 | `max_audio_file = 5`, 5 MB |
| 음성 변환(선택) | `webapp/google-speech-api.sh`(74줄)가 업로드 음성 파일을 Google Speech API로 텍스트 변환 | `doc/how-to-use-google-speech-api.md` |

### MySQL `sbdb` — 테이블 3개

| 테이블 | 열 | 덤프 기록 행 수 |
|---|---|---:|
| `audio_table` | `file_id`(PK) · `name_orig` · `name_save` · `reg_time` · `store_name` · `password` · `audio_msg` · `ip_address` · `bell_number` | 126 (08-11) → **130** (08-13) |
| `event_table` | `file_id`(PK) · `event_date` · `reg_time` · `store_name` · `password` · `event_msg` · `ip_address` · `bell_number` | 12 → **19** |
| `store_info` | `id`(PK) · `password` · `name` · `email` | 5 → **5** |

<sub>`mysql/sbdb-*.sql` 5개 중 행이 들어 있는 것은 `sbdb-20180811-1600.sql`(42,080 B)과 `sbdb-20180813-0100.sql`(35,272 B) 두 개이며, 나머지 3개(2018-09-21 · 2018-11-25 · 2019-11-16, 2,853 B)는 스키마만 있습니다. 행 수는 `INSERT INTO … VALUES ('…')` 튜플 줄을 센 값(산출)입니다. DB 비밀번호는 파일이 아니라 환경 변수 `DB_PASSWORD`로 지정합니다(`webapp_config.php`, `mysql/config.py`, `sensor/config_sensor.py`).</sub>

### 웹앱(`webapp/`) 33개 PHP 모듈

| 묶음 | 파일 수 | 예 | 하는 일 |
|---|---:|---|---|
| `popup_*` | 8 | `popup_audio_file.php`, `popup_event_store_name.php`, `popup_password.php` | 입력 팝업 조각 |
| `audio_*` | 7 | `audio_upload.php`, `audio_file_list.php`, `audio_download.php`, `audio_file_remove.php` | 음성 파일 업로드·목록·삭제·다운로드 |
| `event_*` | 7 | `event_upload.php`, `event_announce.php`, `event_file_view.php` | 이벤트 파일·공지 |
| `user_*` | 6 | `user_login.php`, `user_signup.php`, `user_logout.php` | 회원가입·로그인·로그아웃 |
| 기타 | 5 | `home.php`, `menu1.php`, `menu2.php`, `information_footer.php`, `webapp_config.php` | 홈·메뉴·설정 |

<sub>`webapp/` 전체는 56파일(2,540줄) — PHP 33 + `webapp/images/` 21 + `font-awesome.min.css` + `google-speech-api.sh`. 구성: `webapp_config.php`의 `$table_name_audio='audio_table'`, `$table_name_event='event_table'`, `$max_audio_file=5`, `$max_file_size=5242880`.</sub>

## 얼굴 인식 실험 (`camera/`)

![Golden Time 얼굴 인식 두 갈래: build-face-dataset → HOG(dataset 30장, encode_faces → encodings.pickle, pi_face_recognition) / SSD(dataset 48장, extract_embeddings → train_model → recognize)](figures/goldentime-camera-pipeline.svg)

<sub>근거: `camera/opencv-face-recognition-hog/`(01-encoding.sh · 02-run.sh · encode_faces.py · pi_face_recognition.py · `encodings.pickle` 23,867 B), `camera/opencv-face-recognition-ssd/`(01-dataset.sh · 02-train.sh · 03-run-*.sh 4개 · extract_embeddings.py · train_model.py · recognize.py · recognize_video.py · `output/{embeddings,le,recognizer}.pickle`), `camera/build-face-dataset/`(build_face_dataset.py · search_bing_api.py · haarcascade XML). 스크립트 16개 827줄.</sub>

| 갈래 | 데이터셋 (이 디렉터리 실측) | 모델·산출물 | 실행 |
|---|---|---|---|
| HOG (Raspberry Pi) | **30장** — geunsik 11 · seongmin 11 · hyunjun 8 | `face_recognition` 인코딩 → `encodings.pickle` (23,867 B) | `./01-encoding.sh && ./02-run.sh` |
| SSD + OpenFace | **48장** — geunsik 11 · seongmin 11 · hyunjun 8 · adrian 6 · trisha 6 · unknown 6 | `res10_300x300_ssd_iter_140000.caffemodel`(10.6 MB) + `openface_nn4.small2.v1.t7`(31.5 MB) → `embeddings.pickle`(27,564 B) → `train_model.py` → `le.pickle` · `recognizer.pickle`(50,966 B) | `./01-dataset.sh && ./02-train.sh && ./03-run-camera.sh` |
| 데이터 수집 | `build-face-dataset/` — Bing 검색(`search_bing_api.py`) + Haar cascade 얼굴 검출 | `haarcascade_frontalface_default.xml` | `build_face_dataset.py` |

## 문서 (`doc/`) 13파일 · 2,193줄

| 파일 | 줄 | 내용 |
|---|---:|---|
| [`../doc/README.md`](../doc/README.md) | 16 | 읽는 순서 (Step1 Google Speech API → Step2 RPi3 보드) |
| [`../doc/how-to-setup-rpi3-board.md`](../doc/how-to-setup-rpi3-board.md) | 1,062 | Raspbian 설치부터 한글·브라우저·서버 설정까지 |
| [`../doc/how-to-use-google-speech-api.md`](../doc/how-to-use-google-speech-api.md) | 234 | Google Speech API 키 발급·PHP 개발환경 |
| [`../doc/how-to-use-grafana.md`](../doc/how-to-use-grafana.md) | 19 | Grafana 소개·MySQL 연동 |
| [`../doc/kill-pir-sensor-program-in-mobaxterm.md`](../doc/kill-pir-sensor-program-in-mobaxterm.md) | 12 | PIR 프로그램 종료·직접 실행 방법 |
| [`../doc/rpi-zero-wifi-setup.md`](../doc/rpi-zero-wifi-setup.md) | 63 | RPi3–RPi Zero UART·무선 설정 |
| [`../doc/how-make-gif-file.md`](../doc/how-make-gif-file.md) | 13 | GIF 만들기 메모 |
| [`../doc/manual/mark-down-manual.md`](../doc/manual/mark-down-manual.md) | 265 | 마크다운 안내 |
| [`../doc/manual/git-manual.md`](../doc/manual/git-manual.md) · [`html-manual.md`](../doc/manual/html-manual.md) | 37 · 33 | git/github · 홈페이지 기초 |
| [`../doc/manual/using-vi.txt`](../doc/manual/using-vi.txt) | 19,911 B | vi 사용법 |
| [`../doc/rpi-zero-usb-ethernet-with-win10.png`](../doc/rpi-zero-usb-ethernet-with-win10.png) | — | Win10 USB 이더넷 설정 화면 |

<sub>11개 Markdown + `using-vi.txt` + PNG 1장 = 13파일, 2,193줄(산출).</sub>

## 데모·아이디어 그림 (`pic/`)

| 그림 | 내용 |
|---|---|
| [`../pic/demo01.png`](../pic/demo01.png) | 웹앱 로그인 화면(회원 관리 · 상점 음성파일 관리 · 상점 이벤트 관리 · 이벤트 알림 메뉴) |
| [`../pic/demo02.png`](../pic/demo02.png) | 모바일 웹 화면 — 홈과 음성 오디오 파일 업로드 |
| [`../pic/idea-sketch.jpg`](../pic/idea-sketch.jpg) | 손그림 아이디어 스케치(무인 운영: PIR 센서 · 스피커 · 화면) |
| [`../pic/carrot.png`](../pic/carrot.png) · [`../pic/onion.png`](../pic/onion.png) | 데모용 채소 아이콘(당근 8 KB · 양파 6 KB) |
| [`../pic/rpi3-board.jpg`](../pic/rpi3-board.jpg) | Raspberry Pi 3 보드 사진(5.8 MB — 용량 때문에 링크만) |

## 테스트와 검증

```bash
sh tests/test_launcher.sh                                # launcher: system() mock, 성공 1 + 실패 12조합
for f in $(find webapp trash -name '*.php'); do php -l "$f"; done
gcc -Wall -fsyntax-only launcher.c
python2 -m py_compile sensor/*.py mysql/*.py
```

<sub>[`../tests/test_launcher.sh`](../tests/test_launcher.sh)(33줄)는 `__wrap_system` mock으로 `launcher.c`가 (1) daemon-reload → (2) restart apache2 → (3) detector.py 순서로 3번 명령을 부르고, 실패 시 그 단계 이후를 실행하지 않고 0이 아닌 종료 상태를 내는지 확인합니다. 실제 서비스나 센서는 시작하지 않습니다.</sub>

## 저장소 구성

![저장소 구성: webapp 56파일 2,540줄, doc 13파일 2,193줄, camera 107파일 860줄(camera는 스크립트만), mysql 10파일 957줄, trash 9파일 773줄, sensor 11파일 320줄, root 4파일 190줄, tests 1파일 33줄](figures/goldentime-repo-map.svg)

<sub>2027-01-03 `dd11ea1` 트리를 직접 세어 산출(`.git`·`docs`·`pic`·`fonts`·`audio`·`assets` 제외). camera의 107파일에는 이미지 81 · 모델 4 · XML 2 등이 함께 들어 있어 줄 수는 스크립트(.py/.sh)와 README만 셉니다.</sub>

```text
launcher / launcher.c            Apache 재시작 + PIR 센서 프로그램 런처 (ARM 32bit 바이너리 + 소스)
index.html                       5초 후 webapp/home.php 로 이동
webapp/                          PHP 33파일 (회원·음성·이벤트·팝업) + images 21 + google-speech-api.sh
sensor/                          detector.py · module_play.py · config_sensor.py · 테스트 2 · pir_sound/wav 5 · GPIO cheatsheet PDF
mysql/                           DB·테이블 생성 스크립트 4개(py) + sbdb 덤프 5개(sql) + config.py
camera/                          build-face-dataset / HOG / SSD+OpenFace 실험
doc/                             RPi3 설치·Speech API·Grafana·vi 매뉴얼 13파일
pic/                             데모 스크린샷·아이디어 스케치 6장
tests/                           test_launcher.sh
docs/                            이 허브 + SVG 4장 + make_figures.py
```

## 알아둘 점

- **외부망에 공개하지 마세요.** 루트 README가 명시하듯 웹앱은 사용자 입력을 SQL 문에 직접 넣는 부분이 있고 비밀번호를 평문으로 비교합니다. 내부 데모 환경 전용입니다.
- Apache 사용자(`www-data`)에게 비밀번호 없는 전체 sudo 권한을 주지 말고, 런처는 관리자 계정에서 실행하라고 README가 안내합니다. DB 비밀번호는 `DB_PASSWORD` 환경 변수로 지정합니다.
- `sensor/`·`mysql/` 스크립트는 **Python 2 문법**입니다(`print "…"`, `MySQLdb`). Python 3에서 그대로 실행되지 않습니다.
- `camera/`의 SSD 폴더에는 `unknown`(6장)이 학습 데이터셋 안에 포함되어 있고, `images/`에는 데모용 `adrian.jpg`·`patrick_bateman.jpg`가 있습니다. 인식 성능 수치는 저장소에 없습니다.
- `doc/`의 Google Speech API 문서는 무료 키 발급 시절 기준이며, 링크·절차의 최신성은 별도 확인이 필요합니다.
- 이 저장소는 같은 시스템의 자매 저장소 `ums`와 구조가 거의 같지만 **런처 오류 처리와 테스트가 다릅니다**(golden-time: `run_command` + `tests/test_launcher.sh`; ums: 자동화 테스트 없음).

## 재생성

```bash
python3 docs/figures/make_figures.py   # SVG 4장 재생성 (표준 라이브러리만 사용)
```
