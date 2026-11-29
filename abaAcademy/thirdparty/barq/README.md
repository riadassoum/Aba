# BARQ

BARQ is a fast Arabic diacritization (Tashkeel) library developed by [PlanetBlindTech](https://github.com/PlanetBlindTech) with assistance from [Riad Assoum](https://github.com/riadassoum) for screen readers and Arabic TTS pipelines.

It combines a statistical and morphological decoder with a quantized neural model (`LightningBiIrab`) in a single 6.72 MB model file (`models/barq.tash`).

## Highlights

- **High speed:** Sustains 50K–55K words/s on a single thread and over 125K words/s multi-threaded, with ~70 ms model load time.
- **Compact model:** Ships as a single model (`models/barq.tash`) covering 350,726 indexed words plus OOV and morphological analysis.
- **Deterministic output:** Single-threaded and multi-threaded runs produce bit-identical UTF-8 output.
- **Cross-platform:** Prebuilt binaries and wrappers for Linux, Windows, Android, Python, and C/C++.

## Usage

Run commands from the repository root.

### CLI

Linux:

```bash
./linux/barq ./models/barq.tash --text "تعمل مكتبة برق على تشكيل النصوص العربية بدقة عالية."
./linux/barq ./models/barq.tash --file input.txt --out output.txt --threads 4
echo "مرحبا بكم في مكتبة برق" | ./linux/barq ./models/barq.tash
./linux/barq ./models/barq.tash --bench input.txt --iters 10 --threads 4
```

Windows:

```powershell
.\windows\barq.exe .\models\barq.tash --text "تعمل مكتبة برق على تشكيل النصوص العربية بدقة عالية."
.\windows\barq.exe .\models\barq.tash --file input.txt --out output.txt --threads 4
.\windows\barq.exe .\models\barq.tash --bench input.txt --iters 10 --threads 8
```

Pass `--threads 0` to use all available CPU cores.

### Python

```python
import sys
sys.path.insert(0, "python")
from tashkeel_py import TashkeelEngine

engine = TashkeelEngine("models/barq.tash")
print(engine.diacritize("أعلنت الشركة عن إطلاق تحديثات نظام التشغيل الجديدة."))
results = engine.diacritize_lines(["الجملة الأولى", "الجملة الثانية"], threads=4)
```

### Android

Copy `android/jniLibs/{arm64-v8a,armeabi-v7a,x86_64}/libbarq.so` to `app/src/main/jniLibs/`, `android/barq.java` to `app/src/main/java/com/planetblindtech/barq/barq.java`, and `models/barq.tash` to `app/src/main/assets/barq.tash`.

```java
import com.planetblindtech.barq.barq;

try (barq engine = barq.fromAssets(context)) {
    String text = engine.diacritize("مرحبا بكم في مكتبة برق");
    String[] batch = engine.diacritizeBatch(new String[]{
        "فتح إعدادات الشبكة اللاسلكية",
        "تحديث تطبيقات النظام على الهاتف"
    });
}
```

### C / C++

C API (`cpp/include/tashkeel/barq.h`):

```c
#include <stdio.h>
#include <string.h>
#include "tashkeel/barq.h"

int main(void) {
    void* eng = barq_create("models/barq.tash");
    if (!eng) return 1;

    const char* text = "تعمل مكتبة برق على تشكيل النصوص العربية";
    char out_buf[4096];
    size_t out_len = 0;

    if (barq_diacritize_into(eng, text, strlen(text), out_buf, sizeof(out_buf), &out_len)) {
        printf("%.*s\n", (int)out_len, out_buf);
    }

    barq_destroy(eng);
    return 0;
}
```

C++17 API (`cpp/include/tashkeel/diacritizer.hpp`):

```cpp
#include <iostream>
#include "tashkeel/diacritizer.hpp"

int main() {
    tashkeel::Diacritizer engine;
    if (!engine.load("models/barq.tash")) return 1;
    std::cout << engine.diacritize("أعلنت الشركة عن إطلاق تحديثات النظام.") << "\n";
    return 0;
}
```

## Building from Source

```bash
# Linux (CMake)
./scripts/build_linux.sh

# Linux (GNU Make)
make -j"$(nproc)"

# Windows (MSVC)
scripts\build_windows.bat

# Windows (cross-compile with Zig)
./scripts/build_windows_zig.sh

# Android (NDK)
ANDROID_NDK_HOME=/path/to/android-ndk ./scripts/build_android.sh
```

## Testing

Run the C API test suite (`tests/test_c_api.c`) and Python/CLI test suite (`tests/test_barq.py`):

```bash
mkdir -p build
gcc -O2 -Wall -Wextra -Icpp/include tests/test_c_api.c linux/libbarq.so -Wl,-rpath,'$ORIGIN/../linux' -o build/test_c_api
./build/test_c_api models/barq.tash
pytest -v tests/test_barq.py
```

Verified local test results:

- **C API (`tests/test_c_api.c`):** Passed (`barq_*` and `tashkeel_*` symbols, `barq_diacritize_into` buffer bounds, weights, null guards, `vocab=350726`).
- **Model & Python/CLI suite (`tests/test_barq.py`):** All 5 tests passed (`models/barq.tash` CRC-32 `0x543788ad` integrity, Python wrapper, mixed-text preservation, CLI `--text`/`stdin`/`--file`/`--bench`, and bit-exact SHA-256 determinism across 1, 2, 4, and 8 threads).

## Benchmarks

### Speed

Reference throughput measured on Windows x86_64 AVX2 (varies by hardware and thread count):

| Target | Workload | 1 Thread | 4 Threads | 8 Threads |
|---|---|---|---|---|
| CLI (`barq.exe`) | MSA + Classical (534K words) | 55,375 words/s | 103,968 words/s | 119,041 words/s |
| CLI (`barq.exe`) | Mixed Arabic benchmark | 50,535 words/s | 126,556 words/s | 128,448 words/s |
| Python (`barq.dll`) | Mixed Arabic benchmark | 52,134 words/s | - | 124,259 words/s |

Model load time: 68–73 ms.

### Accuracy

| Dataset | Domain | Words | DER | WER | WER (No-End) | Irab Error |
|---|---|---|---|---|---|---|
| Unified 5-Set Total | MSA + Classical (11,142 sents) | 156,858 | 3.973% | 13.837% | 8.993% | 6.287% |
| Unified 6-Set Total | MSA + Classical + Fadel (11,440 sents) | 200,510 | 4.150% | 14.032% | 9.603% | 5.932% |
| Tigre Val-5k | Classical Hadith & Fiqh | 58,390 | 3.682% | 12.273% | 8.053% | 5.588% |
| Tigre Test-5k | Classical Hadith & Fiqh | 57,983 | 3.728% | 12.267% | 8.116% | 5.541% |
| Fadel (Parquet) | Classical Arabic (298 passages) | 43,652 | 4.845% | 14.732% | 11.796% | 4.657% |
| WikiNews 2014 | Modern News | 16,206 | 3.635% | 13.588% | 5.837% | 9.157% |
| WikiNews 2014 (Multi-ref) | Modern News | 15,358 | 3.575% | 13.322% | 5.710% | 9.031% |
| WikiNews 2024 (Multi-ref) | Modern News | 8,921 | 8.206% | 35.624% | 32.227% | 5.773% |
| I'rab Gold Test (ALL) | MSA + Tech (2,000 sents) | 18,912 | 3.208% | 12.442% | 9.819% | 3.823% |
| I'rab Gold Test (MSA) | Modern Standard Arabic (1,000 sents) | 9,325 | 3.105% | 12.601% | 9.576% | 4.290% |
| I'rab Gold Test (TECH) | Software & Tech UI (1,000 sents) | 9,587 | 3.313% | 12.287% | 10.055% | 3.369% |

You can also evaluate BARQ locally (and optionally compare against Rawi ONNX) using [`tests/benchmark_vs_rawi.py`](tests/benchmark_vs_rawi.py).

## Documentation

For pipeline internals, the `TZSH`/`TASH` binary format, and the `LightningBiIrab` architecture, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## License

GNU General Public License v3.0 or later. See [LICENSE](LICENSE).

## Acknowledgements

We thank [Riad Assoum](https://github.com/riadassoum) for his technical contributions, review, continued support throughout the development of BARQ, and for supporting BARQ as an experimental option in [Fasih](https://github.com/riadassoum/Fasih).
