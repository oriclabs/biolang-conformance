/* NIST's Eckerle4: nonlinear regression. Eckerle4.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"Eckerle4.csv\"]");
    char *x = to_wire(call_on(bl, "col", data, ", \"x\""));
    char *y = to_wire(call_on(bl, "col", data, ", \"y\""));
    /* The model is written in BioLang: the engine calls it for every point. */
    char *model = to_wire(eval(bl, "|x, b| (b[0]/b[1]) * exp(-0.5 * ((x - b[2])/b[1])**2)"));

    const char *starts[] = {"[1.5, 5.0, 450.0]", "[1.0, 10.0, 500.0]"};
    for (int i = 0; i < 2; i++) {
        Json *fit = callf(bl, "nls", "[%s, %s, %s, %s]", x, y, model, starts[i]);
        printf("parameters %s\n", to_wire(jget(fit, "params")));
        printf("standard errors %s\n", to_wire(jget(fit, "std_errors")));
        printf("residual sum of squares %s\n", to_wire(jget(fit, "rss")));
        fflush(stdout);
    }
    return 0;
}
