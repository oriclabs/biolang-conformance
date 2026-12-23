/* NIST's NoInt1: linear regression. NoInt1.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"NoInt1.csv\"]");
    Json *fit = callf(bl, "lm", "[\"y ~ x - 1\", %s]", to_wire(data));

    printf("coefficients %s\n", to_wire(jget(fit, "coefficients")));
    printf("standard errors %s\n", to_wire(jget(fit, "std_errors")));
    printf("R squared %s\n", to_wire(jget(fit, "r_squared")));
    return 0;
}
