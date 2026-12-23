/* NIST's Nelson: nonlinear regression. Nelson.csv has NIST's numbers.
 * NIST fits the logarithm of y, the column log_y. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"Nelson.csv\"]");
    Json *x1 = json_parse(to_wire(call_on(bl, "col", data, ", \"x1\""))), *x2 = json_parse(to_wire(call_on(bl, "col", data, ", \"x2\"")));
    Text pairs = {0};
    for (size_t i = 0; i < jlen(x1); i++)
        text_printf(&pairs, "%s[%.17g, %.17g]", i ? ", " : "", jnum(jat(x1, i)), jnum(jat(x2, i)));
    Text list = {0};
    text_printf(&list, "[%s]", pairs.data);
    char *x = list.data;
    char *y = to_wire(call_on(bl, "col", data, ", \"log_y\""));
    /* The model is written in BioLang: the engine calls it for every point. */
    char *model = to_wire(eval(bl, "|x, b| b[0] - b[1]*x[0] * exp(-b[2]*x[1])"));

    const char *starts[] = {"[2.5, 5e-09, -0.05]", "[2.0, 0.0001, -0.01]"};
    for (int i = 0; i < 2; i++) {
        Json *fit = callf(bl, "nls", "[%s, %s, %s, %s]", x, y, model, starts[i]);
        printf("parameters %s\n", to_wire(jget(fit, "params")));
        printf("standard errors %s\n", to_wire(jget(fit, "std_errors")));
        printf("residual sum of squares %s\n", to_wire(jget(fit, "rss")));
        fflush(stdout);
    }
    return 0;
}
