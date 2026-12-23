/* NIST's ENSO: nonlinear regression. ENSO.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"ENSO.csv\"]");
    char *x = to_wire(call_on(bl, "col", data, ", \"x\""));
    char *y = to_wire(call_on(bl, "col", data, ", \"y\""));
    /* The model is written in BioLang: the engine calls it for every point. */
    char *model = to_wire(eval(bl, "|x, b| b[0] + b[1]*cos(2*3.141592653589793*x/12) + b[2]*sin(2*3.141592653589793*x/12) + b[4]*cos(2*3.141592653589793*x/b[3]) + b[5]*sin(2*3.141592653589793*x/b[3]) + b[7]*cos(2*3.141592653589793*x/b[6]) + b[8]*sin(2*3.141592653589793*x/b[6])"));

    const char *starts[] = {"[10.0, 3.0, 0.5, 44.0, -1.5, 0.5, 26.0, -0.1, 1.5]", "[11.0, 3.0, 0.5, 40.0, -0.7, -1.3, 25.0, -0.3, 1.4]"};
    for (int i = 0; i < 2; i++) {
        Json *fit = callf(bl, "nls", "[%s, %s, %s, %s]", x, y, model, starts[i]);
        printf("parameters %s\n", to_wire(jget(fit, "params")));
        printf("standard errors %s\n", to_wire(jget(fit, "std_errors")));
        printf("residual sum of squares %s\n", to_wire(jget(fit, "rss")));
        fflush(stdout);
    }
    return 0;
}
