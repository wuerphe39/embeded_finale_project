# 제어 시스템 시각화 도구 (Bode Plot / Root Locus Analyzer)

## 프로젝트 개요

전달함수 G(s)를 입력받아 **Bode Plot**과 **Root Locus**를 실시간으로 시각화하는 Python GUI 애플리케이션.  
임베디드 리눅스(Ubuntu) 환경에서 동작하며, 하드웨어 없이 소프트웨어만으로 구현 가능하다.

---

## 시스템 블록도

```mermaid
flowchart LR
    subgraph INPUT["입력 레이어"]
        A["👤 사용자\n(GUI 입력창)"]
    end

    subgraph PARSE["파싱 레이어"]
        B["tf_parser.py\n전달함수 파싱"]
    end

    subgraph CORE["계산 레이어"]
        C["SciPy\nTransferFunction"]
        D["NumPy\n수치 계산"]
    end

    subgraph ANALYSIS["분석 레이어"]
        E["bode.py\nBode Plot 계산\n(magnitude / phase)"]
        F["root_locus.py\nRoot Locus 계산\n(극점 궤적)"]
    end

    subgraph OUTPUT["출력 레이어"]
        G["Bode Plot\n이득여유 / 위상여유"]
        H["Root Locus Plot\nK 슬라이더 연동"]
        I["극점·영점 표시\n안정성 판별 텍스트"]
    end

    subgraph GUI["GUI 레이어 — main.py (Tkinter)"]
        direction TB
        J["Matplotlib Canvas\n(FigureCanvasTkAgg)"]
        K["K 슬라이더 위젯"]
    end

    A -->|"분자/분모 계수 입력"| B
    B -->|"계수 배열"| C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> H
    F --> I
    G --> J
    H --> J
    I --> J
    K -->|"실시간 K 값"| F
```

---

## 개발 환경

| 항목 | 내용 |
|------|------|
| OS | Ubuntu 22.04 LTS (임베디드 리눅스) |
| 언어 | Python 3.10+ |
| GUI | Tkinter (Python 기본 내장) |
| 수치 계산 | NumPy, SciPy (`signal` 모듈) |
| 시각화 | Matplotlib (FigureCanvasTkAgg) |

---

## 주요 기능

### 1. 전달함수 입력
- 분자(numerator) / 분모(denominator) 계수를 GUI 입력창에 직접 입력
- 예: `G(s) = (s + 2) / (s^2 + 3s + 2)` → 분자: `1 2`, 분모: `1 3 2`

### 2. Bode Plot
- 주파수 응답 `|G(jω)|` (magnitude, dB) 및 위상(phase, deg) 자동 계산
- 이득여유(Gain Margin), 위상여유(Phase Margin) 표시
- x축: 로그 주파수 (rad/s), y축: dB / degree

### 3. Root Locus
- `scipy.signal.root_locus()` 기반 극점 궤적 플롯
- 이득(gain) K 슬라이더로 실시간 극점 이동 확인
- 안정 영역(좌반평면) / 불안정 영역 색상 구분

### 4. 극점·영점 표시
- 복소평면(s-plane)에 pole(×), zero(○) 표시
- 안정성 판별 결과 텍스트로 출력 (stable / unstable / marginally stable)

---

## 파일 구조

```
project/
├── main.py           # GUI 진입점 (Tkinter 메인 윈도우)
├── bode.py           # Bode Plot 계산 및 렌더링
├── root_locus.py     # Root Locus 계산 및 렌더링
├── tf_parser.py      # 전달함수 입력 파싱 유틸리티
├── requirements.txt  # 의존 패키지 목록
└── README.md         # 실행 방법 안내
```

---

## 실행 방법

```bash
# 1. 패키지 설치
pip install numpy scipy matplotlib

# 2. 실행
python main.py
```

---

## 구현 계획 (주차별)

| 주차 | 작업 내용 |
|------|-----------|
| 1주차 | 환경 세팅, 전달함수 파싱 모듈 구현 |
| 2주차 | Bode Plot 구현 (magnitude + phase) |
| 3주차 | Root Locus 구현 + K 슬라이더 |
| 4주차 | GUI 통합, 안정성 판별 기능, 시연 영상 촬영 |

---

## 핵심 코드 예시

### 전달함수 정의 (SciPy)
```python
from scipy import signal

# G(s) = (s + 2) / (s^2 + 3s + 2)
num = [1, 2]
den = [1, 3, 2]
sys = signal.TransferFunction(num, den)
```

### Bode Plot
```python
import numpy as np
import matplotlib.pyplot as plt

w, mag, phase = signal.bode(sys)

fig, (ax1, ax2) = plt.subplots(2, 1)
ax1.semilogx(w, mag)
ax1.set_ylabel('Magnitude (dB)')
ax2.semilogx(w, phase)
ax2.set_ylabel('Phase (deg)')
ax2.set_xlabel('Frequency (rad/s)')
plt.tight_layout()
```

### Root Locus
```python
from matplotlib import pyplot as plt

poles = np.roots(den)
zeros = np.roots(num)

plt.axvline(0, color='gray', linewidth=0.5)  # 허수축
plt.plot(poles.real, poles.imag, 'x', markersize=10, label='Poles')
plt.plot(zeros.real, zeros.imag, 'o', markersize=10, label='Zeros')
plt.legend()
plt.grid(True)
```

---

## 제어이론 연계 포인트

- **전달함수 G(s)** → 수업 내용 직결 (분자/분모 다항식, 극점·영점)
- **Bode Plot** → 주파수 응답, 대역폭(bandwidth), `|G(jω)|` dB 표현
- **Root Locus** → 극점 위치와 안정성, Routh-Hurwitz 기준 시각적 확인
- **상태공간 확장** (선택): `A, B, C` 행렬 입력 → 전달함수 자동 변환 가능

---

## 시연 영상 내용 (촬영 계획)

1. 프로그램 실행 화면
2. 전달함수 입력 → Bode Plot 생성
3. K 슬라이더 조작 → Root Locus 실시간 변화
4. 안정/불안정 시스템 비교 데모

---

## 참고 자료

- SciPy Signal 공식 문서: https://docs.scipy.org/doc/scipy/reference/signal.html
- Matplotlib 공식 문서: https://matplotlib.org/stable/
- 수업 교재: 시스템 제어 (강의 슬라이드)
