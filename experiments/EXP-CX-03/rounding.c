#define FFC_IMPL
#include "ffc.h"
#include <assert.h>
#include <string.h>

int main(void) {
  const char *inputs[] = {"9007199254740993", "9007199254740995", "18014398509481983"};
  double expected[] = {0x1p53, 0x1.0000000000002p53, 0x1p54};
  for (int i = 0; i < 3; ++i) {
    double value = 0;
    ffc_parse_double(strlen(inputs[i]), inputs[i], &value);
    assert(value == expected[i]);
  }
}
