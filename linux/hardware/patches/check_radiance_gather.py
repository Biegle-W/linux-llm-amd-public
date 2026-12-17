"""CPU regression test for the reviewed Radiance 2.10.1 HIP source tree."""
from pathlib import Path
import subprocess
import sys
import tempfile


def check(root):
    source = (root / 'libhalo/halo_ar_gather_2rank.hip').read_text()
    start = source.index('int halo_g_dst(')
    helper = source[start:source.index('\n}', start) + 2]
    # Exercise the actual device index arithmetic without loading HIP or a model.
    program = helper + """
#include <cstdio>
int main() {
    int failures = 0;
    for (int width = 1; width <= 512; width *= 2)
    for (int rows = 1; rows <= 8; ++rows)
    for (int pad = 0; pad <= 4; pad += 4)
    for (int rank = 0; rank < 2; ++rank)
    for (int k = 0; k < width * rows; ++k) {
        int pitch = 2 * width + pad;
        int expected = (k / width) * pitch + rank * width + k % width;
        int actual = halo_g_dst(k, width, width * rows, rank, pitch);
        if (actual != expected) {
            if (!failures) std::printf("rows=%d width=%d rank=%d got=%d expected=%d\\n",
                                      rows, width, rank, actual, expected);
            ++failures;
        }
        int stride = width * rows + pad;
        if (halo_g_dst(k, 0, width * rows, rank, stride) != rank * stride + k)
            ++failures;
    }
    std::printf("incorrect offsets: %d\\n", failures);
    return failures != 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / 'check'
        subprocess.run(['c++', '-x', 'c++', '-', '-o', exe], input=program, text=True, check=True)
        return subprocess.run([exe]).returncode


if __name__ == '__main__':
    sys.exit(check(Path(sys.argv[1])))
