/* NIST's Lanczos1: nonlinear regression. Lanczos1.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"Lanczos1.csv\"]");
    char *x = to_wire(call_on(bl, "col", data, ", \"x\""));
    char *y = to_wire(call_on(bl, "col", data, ", \"y\""));
    /* The model is written in BioLang: the engine calls it for every point. */
    char *model = to_wire(eval(bl, "|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-b[3]*x) + b[4]*exp(-b[5]*x)"));

    const char *starts[] = {"[0.5, 0.7, 3.6, 4.2, 4.0, 6.3]", "[1.2, 0.3, 5.6, 5.5, 6.5, 7.6]"};
    for (int i = 0; i < 2; i++) {
        Json *fit = callf(bl, "nls", "[%s, %s, %s, %s]", x, y, model, starts[i]);
        printf("parameters %s\n", to_wire(jget(fit, "params")));
        printf("standard errors %s\n", to_wire(jget(fit, "std_errors")));
        printf("residual sum of squares %s\n", to_wire(jget(fit, "rss")));
        fflush(stdout);
    }
    return 0;
}
