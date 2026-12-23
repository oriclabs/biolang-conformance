/* NIST's Norris: linear regression. Norris.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"Norris.csv\"]");
    Json *fit = callf(bl, "lm", "[%s, %s]", to_wire(call_on(bl, "col", data, ", \"x\"")), to_wire(call_on(bl, "col", data, ", \"y\"")));

    printf("coefficients %s %s\n", to_wire(jget(fit, "intercept")), to_wire(jget(fit, "slope")));
    printf("standard error of the slope %s\n", to_wire(jget(fit, "std_error")));
    printf("R squared %s\n", to_wire(jget(fit, "r_squared")));
    return 0;
}
