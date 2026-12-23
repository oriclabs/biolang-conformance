/* NIST's Chwirut2: nonlinear regression. Chwirut2.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"Chwirut2.csv\"]");
    char *x = to_wire(call_on(bl, "col", data, ", \"x\""));
    char *y = to_wire(call_on(bl, "col", data, ", \"y\""));
    /* The model is written in BioLang: the engine calls it for every point. */
    char *model = to_wire(eval(bl, "|x, b| exp(-b[0]*x) / (b[1] + b[2]*x)"));

    const char *starts[] = {"[0.15, 0.008, 0.01]", "[0.1, 0.01, 0.02]"};
    for (int i = 0; i < 2; i++) {
        Json *fit = callf(bl, "nls", "[%s, %s, %s, %s]", x, y, model, starts[i]);
        printf("parameters %s\n", to_wire(jget(fit, "params")));
        printf("standard errors %s\n", to_wire(jget(fit, "std_errors")));
        printf("residual sum of squares %s\n", to_wire(jget(fit, "rss")));
        fflush(stdout);
    }
    return 0;
}
