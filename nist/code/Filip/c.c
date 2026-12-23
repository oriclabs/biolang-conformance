/* NIST's Filip: linear regression. Filip.csv has NIST's numbers.
 * Its columns x2 and on are the powers of x. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"Filip.csv\"]");
    Json *fit = callf(bl, "lm", "[\"y ~ x + x2 + x3 + x4 + x5 + x6 + x7 + x8 + x9 + x10\", %s]", to_wire(data));

    printf("coefficients %s\n", to_wire(jget(fit, "coefficients")));
    printf("standard errors %s\n", to_wire(jget(fit, "std_errors")));
    printf("R squared %s\n", to_wire(jget(fit, "r_squared")));
    printf("F statistic %s\n", to_wire(jget(fit, "f_statistic")));
    return 0;
}
